from django.urls import path

from . import views

urlpatterns = [
    path("", views.landingpage, name="landingpage"),
    path("management/children/", views.childrenList, name="childrenList"),
    path("management/children/archive/", views.childrenArchive, name="childrenArchive"),
    path("management/children/create/", views.childCreate, name="childCreate"),
    path("management/children/<int:pk>/edit/", views.childEdit, name="childEdit"),
    path(
        "management/children/<int:pk>/toggle/",
        views.childToggleVisibility,
        name="childToggle",
    ),
]
