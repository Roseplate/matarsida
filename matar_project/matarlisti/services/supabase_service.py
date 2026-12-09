from supabase import create_client, Client
from django.conf import settings
import time, json, os
from django.contrib.auth.hashers import make_password, check_password

def get_supabase_client() -> Client:
    return create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

def get_user_by_username(username):
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .select('id, firstname, lastname, username, password')
        .eq('username', username.lower())
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None

def get_user_by_telnum(telnum):
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .select('id, firstname, lastname, username, email, phone, bio, created_at')
        .eq('phone', telnum)
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None

def get_user_by_email(email):
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .select('id, firstname, lastname, username, email, phone, bio, created_at')
        .eq('email', email)
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None

def get_user_by_id(user_id):
    '''
    Fetches one user by id for display. Never selects the password hash.
    '''
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .select('id, firstname, lastname, username, email, phone, bio, created_at')
        .eq('id', user_id)
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None

def create_user(firstname, lastname, username, password, bio, phone, email):
    '''
    I am using djangos inbuilt make and check password hashes which uses random salts aswell and the raw password is not saved here
    '''
    supabase = get_supabase_client()
    response = supabase.table('users').insert({
        'firstname': firstname,
        'lastname': lastname,
        'username': username,
        'password': make_password(password),
        'bio': bio,
        'phone': phone,
        'email': email
    }).execute()
    return response.data[0]

def auth_user(username, password):
    '''
    Returns the user dict if username and password match otherwise it returns None
    '''
    user = get_user_by_username(username)
    if user and check_password(password, user['password']):
        return user
    return None

def update_user(user_id, firstname, lastname, bio,phone, email):
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .update({
            'firstname':firstname,
            'lastname': lastname,
            'bio': bio,
            'phone': phone,
            'email': email,
        })
        .eq('id', user_id)
        .execute()
    )
    return response.data[0] if response.data else None

def check_user_password(user_id, password):
    '''
    returns true if password matches the stored hash for the user
    '''
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .select('password')
        .eq('id', user_id)
        .limit(1)
        .execute()
    )
    return bool(response.data) and check_password(password, response.data[0]['password'])

def update_password(user_id, new_password):
    supabase = get_supabase_client()
    response = (
        supabase.table('users')
        .update({
            'password': make_password(new_password)
            })
        .eq('id', user_id)
        .execute()
    )
    return response.data[0] if response.data else None
    

def upload_matarsidur_image(stad_id, image_file):
    """
    Uploads an image to the 'Images' bucket with the matarsidur id as the
    file name, then saves the public URL in matarsidur.img.
    Uploading again for the same id overwrites the old image.
    """
    supabase = get_supabase_client()
    file_name = str(stad_id)

    supabase.storage.from_(os.getenv("SUPABASE_BUCKET")).upload(
        path=file_name,
        file=image_file.read(),
        file_options={
            'content-type': image_file.content_type,
            'upsert': 'true',
        },
    )

    public_url = supabase.storage.from_(os.getenv("SUPABASE_BUCKET")).get_public_url(file_name)
    # ?v=... makes browsers load the new image after a replacement
    public_url = f"{public_url}?v={int(time.time())}"

    supabase.table('matarsidur').update({'img': public_url}).eq('id', stad_id).execute()
    return public_url

def get_users():
    '''Fetches all users in the users table in the database'''
    supabase = get_supabase_client()
    response = supabase.table('users').select("*").execute()
    return response.data

def get_matarlisti():
    """
    Fetches all restaurants ordered by id. If the storage bucket has an image
    named after a restaurants id. That image is used instead of the img column 
    so images added straight to storage show up too.
    """
    supabase = get_supabase_client()
    response = supabase.table('matarsidur').select('*').order('id').execute()
    restaurants = response.data

    bucket = supabase.storage.from_(os.getenv("SUPABASE_BUCKET"))
    storage_images = {}
    for obj in bucket.list():
        file_id = obj['name'].split('.')[0]
        # updated_at changes when the file is replaced
        version = obj.get('updated_at') or ''
        storage_images[file_id] = f"{bucket.get_public_url(obj['name'])}?v={version}"

    for restaurant in restaurants:
        image_url = storage_images.get(str(restaurant['id']))
        if image_url:
            restaurant['img'] = image_url

    return restaurants
  
'''
# THE WHOLE INDEX FILE FILTERING SYSTEM 
'''
CATEGORIES = {
    'sweets': 'Sweets',
    'restaurant': 'Restaurant',
    'takeaway': "Takeaway",
}

def get_stadir(start=0, amount=20, user_id=None, category=None):
    '''
    Gets places and if category is given it only shows places whose categories in the json list is
    '''
    supabase = get_supabase_client()
    query = (
        supabase.table('matarsidur')
        .select('''
        *,
        visits(count)
        ''')
        .order('id')
    )
    if user_id:
        query = query.eq('visits.user', user_id)
    else:
        query = query.is_('visits.user', "null")

    if category:
        query = query.contains('categories', json.dumps([category]))
    response = query.gte('id', start).lt('id', start+amount).execute()
    return response.data

STAD_SELECT = '*, owner_user:users!owner(id, username, firstname, lastname)'

def get_stad(stad_id):
    '''
    Fetches a single restaurant based on id. Takes one argument which is the id.

    Example: posts/<int:post_id>/
    '''
    supabase = get_supabase_client()
    response = (
        supabase.table('matarsidur')
        .select(STAD_SELECT)
        .eq('id', stad_id)
        .execute()
    )
    return response.data

def create_stad(name, description, categories, owner_id, image=None):
    supabase = get_supabase_client()
    response = supabase.table('matarsidur').insert({
        'name': name,
        'description': description,
        'categories': categories,
        'img': '',
        'owner': owner_id,
    }).execute()
    stadur = response.data[0]

    if image:
        stadur['img'] = upload_matarsidur_image(stadur['id'], image)
    return stadur
def get_user_visits(user_id, start=0, amount=20):
    '''
    Fetches all visits belonging to a user according to start and amount
    '''
    supabase = get_supabase_client()
    response = (
        supabase.table('visits')
        .select('matarsidur(*)')
        .eq('user', user_id)
        .gte('id', start)
        .lt('id', start+amount)
        .execute()
    )
    return list(map(lambda x: x["matarsidur"], response.data))

def get_user_place_visits(user, place):
    supabase = get_supabase_client()
    response = (
        supabase.table('visits')
        .select('*')
        .eq('user', user)
        .eq('place', place)
        .execute()
    )
    return response.data

def add_visit(user, place):
    supabase = get_supabase_client()
    response = supabase.table('visits').insert({
        'user': user,
        'place': place,
    }).execute()
    print(response)
    return response.data[0]
