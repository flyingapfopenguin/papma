from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template import loader

from .forms import ChildForm
from .models import Child

# Create your views here.


@login_required
def landingpage(request):
    template = loader.get_template("management/landingpage.html")
    is_manager = request.user.groups.filter(name="Manager").exists()
    return HttpResponse(template.render({"is_manager": is_manager}, request))


@login_required
def childrenList(request):
    """Shows the active (visible) children"""
    if not request.user.groups.filter(name="Manager").exists():
        template = loader.get_template("management/403_NoManager.html")
        return HttpResponse(template.render({}, request))

    children = Child.objects.filter(visible=True).order_by("name")
    context = {
        "children": children,
        "show_archive_button": Child.objects.filter(visible=False).exists(),
        "is_archive": False,
    }
    return render(request, "management/childrenList.html", context)


@login_required
def childrenArchive(request):
    """Shows the archive (non-visible children)"""
    if not request.user.groups.filter(name="Manager").exists():
        template = loader.get_template("management/403_NoManager.html")
        return HttpResponse(template.render({}, request))
    children = Child.objects.filter(visible=False).order_by("name")
    context = {
        "children": children,
        "is_archive": True,
    }
    return render(request, "management/childrenList.html", context)


@login_required
def childCreate(request):
    """Creates a new child"""
    if not request.user.groups.filter(name="Manager").exists():
        template = loader.get_template("management/403_NoManager.html")
        return HttpResponse(template.render({}, request))
    if request.method == "POST":
        form = ChildForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Child "{form.cleaned_data["name"]}" has been successfully created.',
            )
            return redirect("management:childrenList")
    else:
        form = ChildForm()

    return render(
        request, "management/childForm.html", {"form": form, "title": "Add New Child"}
    )


@login_required
def childEdit(request, pk):
    """Edits an existing child"""
    if not request.user.groups.filter(name="Manager").exists():
        template = loader.get_template("management/403_NoManager.html")
        return HttpResponse(template.render({}, request))
    child = get_object_or_404(Child, pk=pk)

    if request.method == "POST":
        form = ChildForm(request.POST, instance=child)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Child "{form.cleaned_data["name"]}" has been successfully updated.',
            )
            return redirect("management:childrenList")
    else:
        form = ChildForm(instance=child)

    return render(
        request,
        "management/childForm.html",
        {"form": form, "title": f"Edit Child: {child.name}"},
    )


@login_required
def childToggleVisibility(request, pk):
    """Toggles the visibility of a child"""
    if not request.user.groups.filter(name="Manager").exists():
        template = loader.get_template("management/403_NoManager.html")
        return HttpResponse(template.render({}, request))
    child = get_object_or_404(Child, pk=pk)
    child.visible = not child.visible
    child.save()

    status = "visible" if child.visible else "archived"
    messages.success(request, f'Child "{child.name}" is now {status}.')

    if child.visible:
        return redirect("management:childrenList")
    else:
        return redirect("management:childrenArchive")
