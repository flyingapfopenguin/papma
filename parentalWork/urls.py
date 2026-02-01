from django.urls import path

from . import views

urlpatterns = [
    path("", views.parentHoursOverview, name="parentHoursOverview"),
    path("child/<int:pk>/", views.parentHoursChild, name="parentHoursChild"),
    path("child/<int:child_pk>/add-work/", views.addWork, name="addWork"),
    path("work/<int:pk>/approve/", views.approveWork, name="approveWork"),
    path("work/<int:pk>/reject/", views.rejectWork, name="rejectWork"),
    path(
        "child/<int:child_pk>/add-correction/",
        views.addCorrectionHours,
        name="addCorrectionHours",
    ),
    path(
        "correction/<int:pk>/delete/",
        views.deleteCorrectionHours,
        name="deleteCorrectionHours",
    ),
    path(
        "child/<int:child_pk>/add-different-hours/",
        views.addDifferentHours,
        name="addDifferentHours",
    ),
    path(
        "different-hours/<int:pk>/delete/",
        views.deleteDifferentHours,
        name="deleteDifferentHours",
    ),
    path("pending-drafts/", views.pendingDraftsOverview, name="pendingDraftsOverview"),
]
