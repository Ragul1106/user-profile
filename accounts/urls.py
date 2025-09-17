from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken import views as drf_views
from accounts.views import RegisterViewSet, ProfileViewSetV1, ProfileViewSetV2

# Routers for versioned endpoints
router_auth = DefaultRouter()
router_auth.register("register", RegisterViewSet, basename="register")

router_v1 = DefaultRouter()
router_v1.register("profile", ProfileViewSetV1, basename="profile-v1")

router_v2 = DefaultRouter()
router_v2.register("profile", ProfileViewSetV2, basename="profile-v2")

urlpatterns = [
    path("admin/", admin.site.urls),

    # Auth
    path("auth/", include(router_auth.urls)),
    path("auth/login/", drf_views.obtain_auth_token, name="login"),

    # Versioned profiles
    path("v1/", include(router_v1.urls)),
    path("v2/", include(router_v2.urls)),
]
