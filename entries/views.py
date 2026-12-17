from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EntryForm, EntrySearchForm
from .models import Entry


def sign_up(request):
    if request.user.is_authenticated:
        return redirect("entry_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()

    return render(request, "registration/sign_up.html", {"form": form})


@login_required
def entry_list(request):
    search_form = EntrySearchForm(request.GET)
    entries = Entry.objects.filter(owner=request.user)
    searched_date = None

    if search_form.is_valid():
        searched_date = search_form.cleaned_data["date"]
        if searched_date:
            entries = entries.filter(entry_date=searched_date)

    return render(
        request,
        "entries/entry_list.html",
        {
            "entries": entries,
            "entry_count": entries.count(),
            "search_form": search_form,
            "searched_date": searched_date,
        },
    )


@login_required
def entry_detail(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)
    return render(request, "entries/entry_detail.html", {"entry": entry})


@login_required
def entry_create(request):
    if request.method == "POST":
        form = EntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.owner = request.user
            entry.save()
            return redirect("entry_list")
    else:
        form = EntryForm()

    return render(
        request,
        "entries/entry_form.html",
        {"form": form, "page_title": "New diary entry"},
    )


@login_required
def entry_update(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)

    if request.method == "POST":
        form = EntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            return redirect("entry_detail", pk=entry.pk)
    else:
        form = EntryForm(instance=entry)

    return render(
        request,
        "entries/entry_form.html",
        {"form": form, "page_title": "Edit diary entry"},
    )


@login_required
def entry_delete(request, pk):
    entry = get_object_or_404(Entry, pk=pk, owner=request.user)

    if request.method == "POST":
        entry.delete()
        return redirect("entry_list")

    return render(
        request,
        "entries/entry_confirm_delete.html",
        {"entry": entry},
    )