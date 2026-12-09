from django.http import HttpResponse
from django.template import loader
from django.shortcuts import render, redirect
from django.urls import reverse
from .services.supabase_service import get_users, get_users, get_matarlisti, add_visit, get_stadir, get_stad, upload_matarsidur_image, create_user, get_user_by_username, auth_user, get_user_visits, get_user_place_visits, get_user_by_id, get_user_by_telnum, update_user, check_user_password, update_password, get_user_by_email, CATEGORIES, create_stad
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST
import re
from django.core.validators import validate_email

# Views
def default(request):
    return redirect("matarlisti")

def matarlisti(request, start=0, amount=20):
    user_id = request.session.get('user_id')
    category = request.GET.get('category', '')
    if category not in CATEGORIES:
        category = '' # will show everything in matarsidur table
    stadir = get_stadir(start, amount, user_id, category)
    return render(request, 'index.html',{
        'stadir': stadir,
        'categories': CATEGORIES,
        'selected': category,
    })

def history(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    visits = get_user_visits(user_id)
    visits.reverse()
    return render(request, "history.html", {'stadir': visits})

def map_view(request):
    return render(request, "map.html", {"stadir": get_matarlisti()})

def profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    user = get_user_by_id(user_id)
    if user is None:
        # failsafe is user was deleted for some reason and the session still exists
        request.session.flush()
        return redirect('login')
    return render(request, 'profile.html', {'user': user})
  
def friends(request):
    # TODO Friends + Fetching, sadly not everyone is your friend
    friends = get_users()
    return render(request, "friends.html", {'friends': friends})

def place(request, stad_id):
    results = get_stad(stad_id)
    if not results:
        return HttpResponse("Place not found", status=404)
    return render(request, 'place.html', {'stadur': results[0]})

def new_place(request):
    user_id = request.session.get('user_id')
    if not user_id:
        if request.headers.get('HX-Request'):
            response = HttpResponse()
            response["HX-Redirect"] = reverse('login')
            return response
        return redirect('login')

    if request.method != "POST":
        return render(request, 'new_place.html', {'categories': CATEGORIES})

    name = request.POST.get('name', '').strip()
    description = request.POST.get('description', '').strip()
    categories = request.POST.getlist('categories')
    image = request.FILES.get('image')

    errors = []
    if not name:
        errors.append("Name is required.")
    if not description:
        errors.append("Description is required.")
    if not categories:
        errors.append("Pick at least one category.")
    elif any(c not in CATEGORIES for c in categories):
        errors.append("Unknown category.")
    if image:
        if not image.content_type.startswith('image/'):
            errors.append("The file must be an image.")
        elif image.size > 5 * 1024 * 1024:
            errors.append("Image can be at most 5 MB.")

    if errors:
        return render(request, "partials/form_message.html", {"errors": errors})

    stadur = create_stad(name, description, categories, user_id, image)

    response = HttpResponse()
    response["HX-Redirect"] = reverse('place', args=[stadur['id']])
    return response
  
# Login Stuff
def login(request):
    if request.method != "POST":
        return render(request, "login.html")
    
    user = auth_user(request.POST.get('username', '').strip().lower(),
                     request.POST.get('password', ''))

    if user is None:
        return render(request, "partials/form_message.html",
                      {"errors": ["Wrong Username or Password."]})

    request.session.cycle_key() # creates a new session id on login to prevent session fixation
    request.session['user_id'] = user['id']
    request.session['username'] = user['username']
    response = HttpResponse()
    response["HX-Redirect"] = reverse("matarlisti")
    return response

@require_POST
def logout(request):
    request.session.flush()
    return redirect('matarlisti')  

def register(request):
    '''
    just creates the user with a hashed password
    '''
    if request.method !="POST":
        return render(request, 'register.html')

    firstname = request.POST.get("firstname", "").strip()
    lastname = request.POST.get("lastname", "").strip()
    username = request.POST.get("username", "").strip().lower()
    password = request.POST.get("password", "")
    password2 = request.POST.get("password2", "")
    bio = request.POST.get("bio", "").strip()
    phone = request.POST.get("phone", "").strip() or None
    email = request.POST.get("email", "").strip() or None

    errors = []
    if not all ([firstname, lastname, username, password]):
        errors.append("Please fill in all fields.")
    if password != password2:
        errors.append("Passwords do not match.")
    if username and get_user_by_username(username):
        errors.append("Username is taken.")
    if phone:
        if not re.fullmatch(r"\d{3}-\d{4}", phone):
            errors.append("Phone number must look like 123-4567.")
        elif get_user_by_telnum(phone):
            errors.append("Phone number is taken.")
    if email:
        try:
            validate_email(email)
        except ValidationError:
            errors.append("Enter a valid email address.")
    if password:
        try:
            validate_password(password)
        except ValidationError as e:
            errors.extend(e.messages)

    if errors:
        return render(request, "partials/form_message.html", {"errors": errors})

    create_user(firstname, lastname, username, password, bio, phone, email)
    return render(request, "partials/form_message.html",
            {"success": f"User '{username}' created. You can now log in."})


def edit_profile(request):
    user_id = request.session.get('user_id')
    if not user_id:
        response = HttpResponse()
        response["HX-Redirect"] = reverse('login')
        return response
    if request.method != "POST":
        user = get_user_by_id(user_id)
        return render(request, 'partials/edit_profile_modal.html', {'user': user})

    firstname = request.POST.get('firstname', '').strip()
    lastname = request.POST.get('lastname', '').strip()
    bio = request.POST.get('bio', '').strip()
    phone = request.POST.get('phone', '').strip() or None
    email = request.POST.get('email', '').strip() or None

    errors = []
    if not all ([firstname, lastname]):
        errors.append("First and last anme are required.")
    if phone:
        if not re.fullmatch(r"\d{3}-\d{4}", phone):
            errors.append("Phone number must look like 123-4567")
        else:
            owner = get_user_by_telnum(phone)
            # only happens if someone else has it already taken
            if owner and owner['id'] != user_id:
                errors.append("Phone number is takne")

    if email:
        try:
            validate_email(email)
        except ValidationError:
            errors.append("enter a valid email address")
    
    if errors:
        return render(request, "partials/form_message.html", {"errors": errors})

    update_user(user_id, firstname, lastname, bio, phone, email)
    response = HttpResponse()
    response["HX-Refresh"] = "true"
    return response

def change_password(request):
    user_id = request.session.get('user_id')
    if not user_id:
        response = HttpResponse()
        response["HX-Redirect"] = reverse("login")
        return response

    if request.method != "POST":
        return render(request, 'partials/edit_password_modal.html')

    old_password = request.POST.get("old_password", "")
    new_password = request.POST.get("new_password", "")
    new_password2 = request.POST.get("new_password2", "")

    errors = []
    if not all ([old_password, new_password, new_password2]):
        errors.append("Please fill in all fields.")
    elif not check_user_password(user_id, old_password):
        errors.append("Current password is wrong.")
    elif new_password != new_password2:
        errors.append("New passwords do not match.")
    else:
        try:
            validate_password(new_password)
        except ValidationError as e:
            errors.extend(e.messages)
    if errors:
        return render(request, "partials/form_message.html", {"errors": errors})

    update_password(user_id, new_password)
    return render(request, "partials/form_message.html",
                  {"success": "Password changed."})

# HTMX
def menubutton(request):
    return render(request, 'partials/menu_button_modal.html')

def edit_password_button(request):
    return render(request, 'partials/edit_password_modal.html')

def edit_profile_button(request):
    return render(request, 'partials/edit_profile_modal.html')

def place_visit_button(request, place: int):
    '''
    On get it creates the button with post to visit places with the amount of visits if there's a user
    On post it updates the number of visits and sends the updated button again
    '''
    user = request.session.get('user_id')

    if not user:
        return HttpResponse()
    
    if request.method == "POST":
        add_visit(user, place)

    visits = len(get_user_place_visits(user, place))
    return render(request, "partials/visit_button.html", {"visits": visits, "place": place})
    
def check_username(request):
    username = request.GET.get('username', "").strip().lower()
    if not username:
        return HttpResponse("")
    if get_user_by_username(username):
        return HttpResponse('<span class="text-red-700">Username Taken</span>')
    return HttpResponse('<span class="text-green-700">Username Available</span>')

def check_telnum(request):
    telnum = request.GET.get('phone', '').strip()
    if not telnum:
        return HttpResponse("")
    owner = get_user_by_telnum(telnum)
    if owner and owner['id'] != request.session.get('user_id'):
        return HttpResponse('<span class="text-red-700">Phone Number Taken</span>')
    return HttpResponse('<span class="text-green-700">Phone Number Available</span>')

def check_email(request):
    email = request.GET.get('email', '').strip()
    if not email:
        return HttpResponse("")
    owner = get_user_by_email(email)
    if owner and owner['id'] != request.session.get('user_id'):
        return HttpResponse('<span class="text-red-700">Email Taken</span>')
    return HttpResponse('<span class="text-green-700">Email Available</span>')

def delete(request):
    return HttpResponse()

# Dev
def upload_image(request, stad_id):
    if request.method == "POST" and 'image' in request.FILES:
        upload_matarsidur_image(stad_id, request.FILES['image'])
        return redirect('restaurantlist')
    return render(request, 'dev/upload_image.html', {'stad_id': stad_id})

def userlist(request):
    users = get_users()
    return render(request, 'dev/userlist.html', {'users': users})

def restaurantlist(request):
    matarlisti = get_matarlisti()
    return render(request, 'dev/restaurantlist.html', {'matarlisti' : matarlisti})