from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Entry


class EntryViewsTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(
            username="journaler",
            password="test-password-123",
        )
        self.other_user = user_model.objects.create_user(
            username="someone-else",
            password="test-password-123",
        )
        self.entry = Entry.objects.create(
            owner=self.owner,
            title="A good day",
            content="I went for a walk.",
        )

    def test_journal_requires_login(self):
        response = self.client.get("/")

        self.assertRedirects(response, "/login/?next=/")

    def test_journal_shows_only_current_users_entries(self):
        self.client.force_login(self.owner)
        private_entry = Entry.objects.create(
            owner=self.other_user,
            title="Private to someone else",
            content="This should not appear.",
        )

        response = self.client.get("/")

        self.assertContains(response, self.entry.title)
        self.assertNotContains(response, private_entry.title)

    def test_journal_can_be_filtered_by_entry_date(self):
        self.client.force_login(self.owner)
        other_entry = Entry.objects.create(
            owner=self.owner,
            title="Another day",
            content="A different entry.",
            entry_date="2000-01-01",
        )

        response = self.client.get(
            "/",
            {"date": self.entry.entry_date.isoformat()},
        )

        self.assertContains(response, self.entry.title)
        self.assertNotContains(response, other_entry.title)
        self.assertContains(response, "Show all")

    def test_owner_can_create_entry(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            "/entries/new/",
            {
                "title": "A new page",
                "entry_date": "2030-07-14",
                "content": "Today was lovely.",
            },
        )

        self.assertRedirects(response, "/")
        entry = Entry.objects.get(title="A new page")
        self.assertEqual(entry.owner, self.owner)
        self.assertEqual(entry.entry_date.isoformat(), "2030-07-14")

    def test_user_cannot_open_another_users_entry(self):
        self.client.force_login(self.other_user)

        response = self.client.get(f"/entries/{self.entry.pk}/")

        self.assertEqual(response.status_code, 404)

    def test_owner_can_open_entry_and_editor(self):
        self.client.force_login(self.owner)

        detail_response = self.client.get(f"/entries/{self.entry.pk}/")
        edit_response = self.client.get(f"/entries/{self.entry.pk}/edit/")
        delete_response = self.client.get(f"/entries/{self.entry.pk}/delete/")

        self.assertContains(detail_response, self.entry.title)
        self.assertContains(detail_response, self.entry.entry_date.strftime("%B"))
        self.assertEqual(edit_response.status_code, 200)
        self.assertContains(delete_response, "Delete this entry?")

    def test_owner_can_delete_entry(self):
        self.client.force_login(self.owner)

        response = self.client.post(f"/entries/{self.entry.pk}/delete/")

        self.assertRedirects(response, "/")
        self.assertFalse(Entry.objects.filter(pk=self.entry.pk).exists())

    def test_auth_pages_render(self):
        self.assertEqual(self.client.get("/login/").status_code, 200)
        self.assertEqual(self.client.get("/sign-up/").status_code, 200)

    def test_sign_up_creates_account(self):
        response = self.client.post(
            "/sign-up/",
            {
                "username": "new-journaler",
                "password1": "a-strong-password-123",
                "password2": "a-strong-password-123",
            },
        )

        self.assertRedirects(response, "/login/")
        self.assertTrue(
            get_user_model().objects.filter(username="new-journaler").exists()
        )
