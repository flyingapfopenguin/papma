from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from management.models import Child

from .forms import CorrectionHoursForm, DifferentWorkingHoursForm, WorkPerformedForm
from .models import (
    CorrectionHours,
    DifferentWorkingHours,
    ParentHoursCalculator,
    WorkPerformed,
)


def is_manager(user):
    """Check if user is in the Manager group"""
    return user.groups.filter(name="Manager").exists()


@login_required
def parentHoursOverview(request):
    """Overview - different views for managers vs parents"""
    user_is_manager = is_manager(request.user)

    if not user_is_manager:
        # Parent view: handle their children
        parent_children = Child.objects.filter(
            parents=request.user,
        )

        if parent_children.count() == 0:
            # Parent has no children assigned
            context = {
                "has_no_children": True,
            }
            return render(
                request, "parentalWork/parentHoursOverviewParent.html", context
            )
        if parent_children.count() == 1:
            # Single child: redirect directly to detail
            return redirect(
                "parentalWork:parentHoursChild", pk=parent_children.first().pk
            )
        # Parent hat multiple children assigned, show selection
        children_data = []
        for child in parent_children:
            balance = ParentHoursCalculator.get_balance_for_child(child)
            pending_drafts = WorkPerformed.objects.filter(
                child=child, draft=True
            ).count()

            children_data.append(
                {
                    "child": child,
                    "balance": balance,
                    "pending_drafts": pending_drafts,
                    "status": (
                        "deficit"
                        if balance < 0
                        else "surplus" if balance > 0 else "balanced"
                    ),
                }
            )

        context = {
            "children_data": children_data,
            "has_no_children": False,
        }
        return render(request, "parentalWork/parentHoursOverviewParent.html", context)

    # Manager view: all visible children with balance calculation
    children = Child.objects.filter(visible=True)
    children_with_balance = []

    deficit_count = 0
    surplus_count = 0
    balanced_count = 0

    for child in children:
        balance = ParentHoursCalculator.get_balance_for_child(child)
        pending_drafts = WorkPerformed.objects.filter(child=child, draft=True).count()

        if balance < 0:
            status = "deficit"
            deficit_count += 1
        elif balance > 0:
            status = "surplus"
            surplus_count += 1
        else:
            status = "balanced"
            balanced_count += 1

        children_with_balance.append(
            {
                "child": child,
                "balance": balance,
                "pending_drafts": pending_drafts,
                "status": status,
            }
        )

    # Sort by balance (deficit first)
    children_with_balance.sort(key=lambda x: x["balance"])

    # Get total pending drafts for badge
    total_pending_drafts = WorkPerformed.objects.filter(draft=True).count()

    context = {
        "children_with_balance": children_with_balance,
        "is_manager": True,
        "total_pending_drafts": total_pending_drafts,
        "deficit_count": deficit_count,
        "surplus_count": surplus_count,
        "balanced_count": balanced_count,
    }

    return render(request, "parentalWork/parentHoursOverviewManager.html", context)


@login_required
def parentHoursChild(request, pk):
    """Detailed view of hours for a specific child"""
    child = get_object_or_404(Child, pk=pk)

    # Permission check
    if (
        not is_manager(request.user)
        and not child.parents.filter(id=request.user.id).exists()
    ):
        messages.error(request, "You don't have permission to view this child's hours.")
        return redirect("parentalWork:parentHoursOverview")

    # Calculate hours
    required_hours = ParentHoursCalculator.get_required_hours_for_child(child)
    performed_hours = ParentHoursCalculator.get_performed_hours_for_child(child)
    performed_hours_with_drafts = ParentHoursCalculator.get_performed_hours_for_child(
        child, include_drafts=True
    )
    correction_hours = ParentHoursCalculator.get_correction_hours_for_child(child)
    balance = ParentHoursCalculator.get_balance_for_child(child)

    # Get all entries for the table
    work_entries = WorkPerformed.objects.filter(child=child)
    correction_entries = CorrectionHours.objects.filter(child=child)
    different_hours = DifferentWorkingHours.objects.filter(child=child)
    pending_drafts = work_entries.filter(draft=True)

    # Combine entries for timeline
    all_entries = []

    for work in work_entries:
        all_entries.append(
            {
                "date": work.date,
                "type": "work",
                "description": work.description,
                "hours": work.numberOfHours,
                "parent": work.parent,
                "draft": work.draft,
                "id": work.id,
                "object": work,
            }
        )

    for correction in correction_entries:
        all_entries.append(
            {
                "date": correction.date,
                "type": "correction",
                "description": correction.description,
                "hours": correction.numberOfHours,
                "parent": None,
                "draft": False,
                "id": correction.id,
                "object": correction,
            }
        )

    # Sort by date (newest first)
    all_entries.sort(key=lambda x: x["date"], reverse=True)

    # Parent relations
    is_parent = child.parents.filter(id=request.user.id).exists()
    is_parent_with_other_children = is_parent and Child.objects.filter(parents=request.user).count() > 1

    context = {
        "child": child,
        "required_hours": required_hours,
        "performed_hours": performed_hours,
        "performed_hours_with_drafts": performed_hours_with_drafts,
        "correction_hours": correction_hours,
        "balance": balance,
        "all_entries": all_entries,
        "different_hours": different_hours,
        "pending_drafts": pending_drafts,
        "is_manager": is_manager(request.user),
        "is_parent": is_parent,
        "is_parent_with_other_children": is_parent_with_other_children,
    }

    return render(request, "parentalWork/parentHoursChild.html", context)


@login_required
def addWork(request, child_pk):
    """Add work entry (draft for parents, final for managers)"""
    child = get_object_or_404(Child, pk=child_pk)

    # Permission check
    if (
        not is_manager(request.user)
        and not child.parents.filter(id=request.user.id).exists()
    ):
        messages.error(request, "You don't have permission to add work for this child.")
        return redirect("parentalWork:parentHoursOverview")

    if request.method == "POST":
        form = WorkPerformedForm(request.POST, user=request.user, child=child)
        if form.is_valid():
            work_entry = form.save(commit=False)
            work_entry.child = child

            # Set draft status based on user type
            work_entry.draft = not is_manager(request.user)

            # If parent, set them as the parent
            if not is_manager(request.user):
                work_entry.parent = request.user

            work_entry.save()

            status = "draft" if work_entry.draft else "entry"
            messages.success(request, f"Work {status} has been successfully created.")
            return redirect("parentalWork:parentHoursChild", pk=child.pk)
    else:
        form = WorkPerformedForm(user=request.user, child=child)

    context = {
        "form": form,
        "child": child,
        "title": "Add Work Entry",
        "is_manager": is_manager(request.user),
    }

    return render(request, "parentalWork/addWork.html", context)


@login_required
@user_passes_test(is_manager)
def approveWork(request, pk):
    """Approve a work draft"""
    work_entry = get_object_or_404(WorkPerformed, pk=pk, draft=True)

    work_entry.draft = False
    work_entry.approvedBy = request.user
    work_entry.approvedAt = timezone.now()
    work_entry.save()

    messages.success(
        request, f'Work entry "{work_entry.description}" has been approved.'
    )

    next_url = request.GET.get('next') or request.POST.get('next')
    if next_url:
        return redirect(next_url)
    return redirect("parentalWork:parentHoursChild", pk=work_entry.child.pk)


@login_required
@user_passes_test(is_manager)
def rejectWork(request, pk):
    """Reject a work draft"""
    work_entry = get_object_or_404(WorkPerformed, pk=pk, draft=True)

    messages.success(
        request, f'Work entry "{work_entry.description}" has been rejected and removed.'
    )
    work_entry.delete()

    next_url = request.GET.get('next') or request.POST.get('next')
    if next_url:
        return redirect(next_url)
    return redirect("parentalWork:parentHoursChild", pk=work_entry.child.pk)


@login_required
@user_passes_test(is_manager)
def addCorrectionHours(request, child_pk):
    """Add correction hours (managers only)"""
    child = get_object_or_404(Child, pk=child_pk)

    if request.method == "POST":
        form = CorrectionHoursForm(request.POST)
        if form.is_valid():
            correction = form.save(commit=False)
            correction.child = child
            correction.save()

            messages.success(request, "Correction hours have been successfully added.")
            return redirect("parentalWork:parentHoursChild", pk=child.pk)
    else:
        form = CorrectionHoursForm()

    context = {
        "form": form,
        "child": child,
        "title": "Add Correction Hours",
    }

    return render(request, "parentalWork/addCorrectionHour.html", context)


@login_required
@user_passes_test(is_manager)
def deleteCorrectionHours(request, pk):
    """Delete correction hours (managers only)"""
    correction = get_object_or_404(CorrectionHours, pk=pk)
    child = correction.child

    messages.success(request, "Correction hours entry has been deleted.")
    correction.delete()

    return redirect("parentalWork:parentHoursChild", pk=child.pk)


@login_required
@user_passes_test(is_manager)
def addDifferentHours(request, child_pk):
    """Add different hours period (managers only)"""
    child = get_object_or_404(Child, pk=child_pk)

    if request.method == "POST":
        form = DifferentWorkingHoursForm(request.POST)
        if form.is_valid():
            different_hours = form.save(commit=False)
            different_hours.child = child
            different_hours.save()

            messages.success(
                request, "Different hours period has been successfully added."
            )
            return redirect("parentalWork:parentHoursChild", pk=child.pk)
    else:
        form = DifferentWorkingHoursForm()

    context = {
        "form": form,
        "child": child,
        "title": "Add Different Hours Period",
    }

    return render(request, "parentalWork/addDifferentHours.html", context)


@login_required
@user_passes_test(is_manager)
def deleteDifferentHours(request, pk):
    """Delete different hours period (managers only)"""
    different_hours = get_object_or_404(DifferentWorkingHours, pk=pk)
    child = different_hours.child

    messages.success(request, "Different hours period has been deleted.")
    different_hours.delete()

    return redirect("parentalWork:parentHoursChild", pk=child.pk)


@login_required
@user_passes_test(is_manager)
def pendingDraftsOverview(request):
    """Overview of all pending drafts for managers"""
    pending_drafts = WorkPerformed.objects.filter(draft=True).order_by("-createdAt")

    context = {
        "pending_drafts": pending_drafts,
    }

    return render(request, "parentalWork/pendingDraftsOverview.html", context)
