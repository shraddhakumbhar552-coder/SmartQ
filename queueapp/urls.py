from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("token/create/", views.create_token, name="create_token"),
    path("token/<int:token_id>/cancel/", views.cancel_token, name="cancel_token"),
    path("api/queue-status/", views.queue_status_api, name="queue_status_api"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/api/", views.admin_queue_api, name="admin_queue_api"),
    path("admin-dashboard/export.csv", views.export_csv, name="export_csv"),
    path("admin-dashboard/call-next/", views.call_next, name="call_next"),
    path("admin-dashboard/token/<int:token_id>/status/", views.update_token_status, name="update_token_status"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("office/", views.admin_dashboard, name="office_dashboard"),
]
