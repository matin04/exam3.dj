from django.shortcuts import render ,redirect,HttpResponse,get_object_or_404
from .models import *
from django.core.mail import send_mail
import random
from server import settings
# Create your views here.


def registration(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        conf_pass = request.POST.get('conf_pass')

        if not username:
            return render(request, 'register.html', {'context': 'username should not be empty'})

        if " " in username:
            return render(request, 'register.html', {'context': 'wrong character in username'})

        if '@' not in email:
            return render(request, 'register.html', {'context': 'email is not correct'})

        if len(password) < 6:
            return render(request, 'register.html', {'context': 'password too short'})
        
        if len(username) < 2:
            return render(request, 'register.html', {'context': 'username too short'})

        if password != conf_pass:
            return render(request, 'register.html', {'context': 'passwords are not same'})

        try:
            user = User(username=username, email=email, is_active=False)
            user.set_password(password)  
            user.save()

            code = random.randint(10000, 100000)
            request.session['user_reg'] = username
            request.session['code'] = f'{code}'

            send_mail(
                'Verify your account',
                f'Your verification code is: {code}',
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False
            )
            return redirect('verify')
        except Exception as ex:
            print(ex)
            return render(request, 'register.html', {'context1': ex})

    return render(request, 'register.html')


def verify(request):
    if request.method=='POST':
        codefe=request.POST.get('code')
        user=User.objects.get(username=request.session['user_reg'])
        if codefe==request.session['code']:
            print('yes')
            user.is_active=True
            user.save()
            return redirect('login')
        return render(request,'verify.html',{'context':'wrong code'})
    return render(request,'verify.html' )


        

from django.contrib.auth.hashers import check_password

def login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
            if check_password(password, user.password):  
                if not user.is_active:
                    return render(request, 'login.html', {'context': 'Account not verified yet'})
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                return redirect('home')
            else:
                return render(request, 'login.html', {'context': 'Wrong password or username'})
        except User.DoesNotExist:
            return render(request, 'login.html', {'context1': 'User not found'})

    return render(request, 'login.html')


def home(request):
    if   'user_id' not in request.session :
        return redirect('login')
    else:
        
        return render(request,'home.html',{'context':request.session['user_id']})
    


def logout(request):
    request.session.flush()
    return render(request,'login.html')


def create_course(request):
    if 'user_id' not in request.session:
        return redirect('login')  

    categories = Category.objects.all()
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        price = request.POST.get('price')
        category_id = request.POST.get('category')
        image = request.FILES.get('image')
        video = request.FILES.get('video')

        category = get_object_or_404(Category, id=category_id)
        author = get_object_or_404(User, id=request.session['user_id'])

        Curs.objects.create(
            title=title,
            description=description,
            price=price,
            category=category,
            author=author,
            image=image,
            video=video
        )
        return redirect('course-list')
    return render(request, 'create_course.html', {'categories': categories})


def course_list(request):
    courses = Curs.objects.all()
    categories = Category.objects.all()

    title = request.GET.get('title')
    category = request.GET.get('category')

    if title:
        courses = courses.filter(title__icontains=title)
    if category:
        courses = courses.filter(category__name__icontains=category)

    return render(request, 'course_list.html', {
        'courses': courses,
        'categories': categories
    })


def update_course(request, id):
    course = get_object_or_404(Curs, id=id)

    if 'user_id' not in request.session or course.author.id != request.session['user_id']:
        return HttpResponse("You don't have permission to edit this course.")

    categories = Category.objects.all()
    if request.method == 'POST':
        course.title = request.POST.get('title')
        course.description = request.POST.get('description')
        course.price = request.POST.get('price')
        category_id = request.POST.get('category')
        course.category = get_object_or_404(Category, id=category_id)
        image = request.FILES.get('image')
        if image:
            course.image = image
        course.save()
        return redirect('course-list')

    return render(request, 'create_course.html', {'course': course, 'categories': categories})

def delete_course(request, id):
    course = get_object_or_404(Curs, id=id)

    if 'user_id' not in request.session or course.author.id != request.session['user_id']:
        return HttpResponse("You don't have permission to delete this course.")

    course.delete()
    return redirect('course-list')


def course_detail(request, course_id):
    course = Curs.objects.get(id=course_id)

    if request.method == 'POST':
        text = request.POST.get('text')
        user_id = request.session.get('user_id')
        if text and user_id:
            Comment.objects.create(course=course, user_id=user_id, text=text)
            return redirect('course-detail', course_id=course.id)

    return render(request, 'course_detail.html', {'course': course})


def create_module(request, course_id):
    course = get_object_or_404(Curs, id=course_id)
    if request.method == 'POST':
        description = request.POST.get('description')
        video = request.FILES.get('video')

        Module.objects.create(
            description=description,
            video=video,
            course=course
        )
        return redirect('module-list', course_id=course.id)
    return render(request, 'create_module.html', {'course': course})


def module_list(request, course_id):
    course = get_object_or_404(Curs, id=course_id)
    modules = Module.objects.filter(course=course)
    return render(request, 'module_list.html', {'course': course, 'modules': modules})

def update_module(request, id):
    module = get_object_or_404(Module, id=id)
    if request.method == 'POST':
        module.description = request.POST.get('description')
        video = request.FILES.get('video')
        if video:
            module.video = video
        module.save()
        return redirect('module-list', course_id=module.course.id)
    return render(request, 'create_module.html', {'module': module})


def delete_module(request, id):
    module = get_object_or_404(Module, id=id)
    course_id = module.course.id
    module.delete()
    return redirect('module-list', course_id=course_id)


def add_comment(request, course_id=None, module_id=None):
    if 'user_id' not in request.session:
        return redirect('login')
    user = get_object_or_404(User, id=request.session['user_id'])
    course = Curs.objects.filter(id=course_id).first()
    module = Module.objects.filter(id=module_id).first()
    message = None
    if request.method == 'POST':
        text = request.POST.get('text')
        if not text or text.strip() == "":
            message = "Comment cannot be empty."
        else:
            Comment.objects.create(
                user=user,
                course=course,
                module=module,
                text=text
            )
            message = "Comment submitted successfully."

            if course:
                return redirect('course-list')
            else:
                return redirect('module-list', course_id=module.course.id)

    return render(request, 'add_comment.html', {
        'course': course,
        'module': module,
        'message': message
    })

def delete_comment(request, comment_id):
    comment = Comment.objects.get(id=comment_id)
    user_id = request.session.get('user_id')
    if user_id == comment.user.id or user_id == comment.course.author.id:
        comment.delete()
        return redirect('course-detail', course_id=comment.course.id)
    return HttpResponse("Permission denied.") 


def profile_view(request, user_id=None):
    if 'user_id' not in request.session:
        return redirect('login')
    if user_id:
        user = get_object_or_404(User, id=user_id)
    else:
        user = get_object_or_404(User, id=request.session['user_id'])
    profile = Profile.objects.filter(user=user).first()
    courses = Curs.objects.filter(author=user)
    return render(request, 'profile.html', {
        'user_obj': user,
        'profile': profile,
        'courses': courses
    })

def update_profile_avatar(request):
    if 'user_id' not in request.session:
        return redirect('login')

    user = get_object_or_404(User, id=request.session['user_id'])
    profile, created = Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        if 'delete_avatar' in request.POST:
            if profile.avatar:
                profile.avatar.delete(save=False)
                profile.avatar = None
                profile.save()
            return redirect('my-profile')

        if 'upload_avatar' in request.POST and request.FILES.get('avatar'):
            profile.avatar = request.FILES['avatar']
            profile.save()
            return redirect('my-profile')
    return render(request, 'update_avatar.html', {'profile': profile})