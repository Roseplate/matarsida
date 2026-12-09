from django.urls import path
from . import views

urlpatterns = [
    # Implemented (Stuff that has been linked to a page and is meant to be seen, even if the page is not finished)
    path('', views.default, name="default"),

    path('matarlisti/', views.matarlisti, name='matarlisti'),
    path('matarlisti/<int:start>/', views.matarlisti),
    path('matarlisti/<int:start>/<int:amount>/', views.matarlisti),
    path('restaurant/<int:stad_id>/', views.place, name='place'),
    path('restaurant/new/', views.new_place, name='new_place'),

    path('profile/', views.profile, name="profile"),

    path('history/', views.history, name="history"),

    path('map/', views.map_view, name="map"),
  
    path('friends/', views.friends, name="friends"),

    # Login/sign up and that stuff
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('register/', views.register, name='register'),
    path('register/check-username/', views.check_username, name='check_username'),
    path('register/check-telnum/', views.check_telnum, name='check_telnum'),
    path('register/check-email', views.check_email, name='check_email'),
  
    #edit profile/password
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/password/', views.change_password, name='change_password'),

    path('htmx/profile-edit-button', views.edit_profile_button, name="edit_profile_button"),
    path('htmx/password-change-button', views.edit_password_button, name="edit_password_button"),

    path('htmx/visit-button/<int:place>', views.place_visit_button, name="visitbutton"),

    path('htmx/button/', views.menubutton, name="menubutton"),
    path('htmx/remove/', views.delete, name="remove"),

    # Debug/Dev, (stuff not meant to be seen, remove before publishing)
    path('userlist/', views.userlist, name='userlist'),
    path('restaurantlist/', views.restaurantlist, name='restaurantlist'),
    path('restaurant/<int:stad_id>/upload/', views.upload_image, name='upload_image'),
    
    # TODO needs to be configured entirely.
]