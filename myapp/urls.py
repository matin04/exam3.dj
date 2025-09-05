from django.urls import path 
from .views import *

urlpatterns = [
    path('register/', registration, name='register'),
    path('login/', login, name='login'),
    path('home/', home, name='home'),
    path('logout/', logout, name='logout'),
    path('verify/', verify, name='verify'),

    path('courses/', course_list, name='course-list'),
    path('courses/create/', create_course, name='create-course'),
    path('courses/update/<int:id>/', update_course, name='update-course'),
    path('courses/delete/<int:id>/', delete_course, name='delete-course'),
    path('courses/<int:course_id>/', course_detail, name='course-detail'),  
    path('courses/<int:course_id>/modules/', module_list, name='module-list'),
    path('courses/<int:course_id>/modules/create/', create_module, name='create-module'),
    path('modules/update/<int:id>/', update_module, name='update-module'),
    path('modules/delete/<int:id>/', delete_module, name='delete-module'),

    path('courses/<int:course_id>/comment/', add_comment, name='add-course-comment'),
    path('modules/<int:module_id>/comment/', add_comment, name='add-module-comment'),

    path('comment/delete/<int:comment_id>/', delete_comment, name='delete-comment'),

    path('profile/', profile_view, name='my-profile'),
    path('profile/<int:user_id>/', profile_view, name='user-profile'),
    path('profile/update-avatar/', update_profile_avatar, name='update-avatar'),
]

