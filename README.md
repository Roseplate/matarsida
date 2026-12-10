### [Tölvubraut](https://tskoli.is/namsbraut/tolvubraut-studentsprof/)         

### [Tækniskólinn](https://tskoli.is/)

# Hlutverk

## - Frontend

    Kristján Skjóldal Haraldsson (@Kristjan2008)


## - Backend

    Emma Róbertsdóttir (@Nubydy)

    Apríl Rós Baldursdóttir (@Roseplate)


# Um appið

Appið okkar leyfir fólki að setja inn sína uppáhalds staði og láta aðra sjá hvað þeim fannst gott þarna. Það er svo hægt að sía um staði sem vinir hafa prófað og hvað þú ert ekki og ert búin að prófa. Þú getur sett inn "review" til þess að vinir þínir geta séð hvað þér fannst um staðinn eða gefið því like ef þú nennir ekki að gera "review".

# User Stories

Sem **notandi**, *langar mér* að geta **séð hvar ég hef ekki borðað** *til að* **prófa nýja staði**.

Sem **notandi**, *langar mér* að geta **séð hvað vinum mínum finnst um staði** *til að* **sjá hvað er gott** og **tengjast þeim nánar**.

Sem **notandi**, *langar mér* að geta **deilt hvar ég hef borðað** og **hvað mér finnst** *til að* **deila lífinu mínu með fólki sem mér þykir kært um**. 

# Wireflow (Clickable Image)
<a href="./images/Wireflow.png">
    <img src="./images/Wireflow.png" width="1000" height="900"></img>
</a>

<br>
<br>

# Staflar og Söfn

- Framework: [Django (Python)](https://www.djangoproject.com/)
- Frontend Library: [HTMX](https://htmx.org/)
- CSS og Styling: [tailwind](https://tailwindcss.com/)
- Gagnavinnsla: [postgreSQL (supabase)](https://supabase.com/)

# [Figma Prototype](https://www.figma.com/proto/GsLyxnO6NFodbGyZs8zHYA/food-app-thing?node-id=59-22&p=f&t=0DjG0HzfZRkacNlf-1&scaling=min-zoom&content-scaling=fixed&page-id=0%3A1&starting-point-node-id=59%3A9)
Gætir þurft að biðja/bíða eftir leyfi


# Database:

## Tables:

**<b>users</b> ↓**

| Column Name | Description                                                       |
|-------------|-------------------------------------------------------------------|
| id          | Auto incrementing unique identifier for every user when they get created |
| created_at  | when the user was created                                         |
| firstname   | users first name                                                  |
| lastname    | users last name                                                   |
| username    | users username (use this when logging in)                         |
| password    | Hashed and salted password                                        |
| bio         | small description that the user *can* put in                      |
| email       | email of the user that they *can* put in                          |
| phone       | phone of the user that they *can* put in                          |


**<b>matarsidur</b> ↓**

| Column Name | Description                                           |
|-------------|-------------------------------------------------------|
| id          | auto incrementing unique identifier for the place     |
| inserted_at | When was it was created                               |
| updated_at  | When was it was last updated                          |
| name        | name of the place                                     |
| img         | image of the place stored in a storage db in Supabase |
| description | Description of the place that owner puts              |
| categories  | json dict of categories                               |
| owner       | reference to the user's id                            |
| latitude    | latitude of where the place is                        |
| longitude   | longitude of where the place is                       |
|             |                                                       |

**<b>visits</b> ↓**

| Column Name | Description                 |
|-------------|-----------------------------|
| id          | self incrementing unique id |
| created_at  | when the visit was created  |
| user        | reference to the user's id  |
| place       | reference to the place id   |


**<b>posts</b> ↓**

| Column Name | Description                              |
|-------------|------------------------------------------|
| id          | self incrementing unique id for the post |
| created_at  | when it was created                      |
| created_by  | reference to the user's id               |
| text        | what was said in the post                |






# Images
### **Database Image**
<a href="./images/Database_Structure.png">
    <img src="./images/Database_Structure.png" width="800 height="600></img>
</a>

### **Index** 

<a href="./images/Vefforitun_index.png">
    <img src="./images/Vefforitun_index.png" width="800" height="600"></img>
</a>

### **Login** 
<a href="./images/Vefforitun_login.png">
    <img src="./images/Vefforitun_login.png" width="800" height="600"></img>
</a>

### **Map** 
<a href="./images/Vefforitun_map.png">
    <img src="./images/Vefforitun_map.png" width="800" height="600"></img>
</a>

### **Place** 
<a href="./images/Vefforitun_place.png">
    <img src="./images/Vefforitun_place.png" width="800" height="600"></img>
</a>

### **Register** 
<a href="./images/Vefforitun_register.png">
    <img src="./images/Vefforitun_register.png" width="800" height="600"></img>
</a>



# Project Structure


```
.
├── images
│   └──
├── matar_project
│   ├── assets
│   │   └── css
│   │       └── tailwind.css
│   ├── matarlisti
│   │   ├── migrations
│   │   │   └── __init__.py
│   │   ├── services
│   │   │   ├── __init__.py
│   │   │   └── supabase_service.py
│   │   ├── templates
│   │   │   ├── dev
│   │   │   │   ├── restaurantlist.html
│   │   │   │   ├── upload_image.html
│   │   │   │   └── userlist.html
│   │   │   ├── partials
│   │   │   │   ├── edit_password_modal.html
│   │   │   │   ├── edit_profile_modal.html
│   │   │   │   ├── footer.html
│   │   │   │   ├── form_message.html
│   │   │   │   ├── header.html
│   │   │   │   ├── head.html
│   │   │   │   └── map_component.html
│   │   │   │   ├── menu_button_modal.html
│   │   │   │   └── place_component.html
│   │   │   │   └── visit_button.html
│   │   │   ├── friends.html
│   │   │   ├── history.html
│   │   │   ├── index.html
│   │   │   ├── login.html
│   │   │   ├── place.html
│   │   │   ├── profile.html
│   │   │   └── register.html
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   ├── views.py
│   │   └── .env
│   ├── matar_project
│   │   ├── asgi.py
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── manage.py
├── .gitignore
├── README.md
└── requirements.txt
```

# Samantekt

## Núverandi virkni

- Notendur geta skráð sig inn, skráð sig út og búið til aðgang.
- Innskráðir notendur geta skoðað og breytt prófílnum sínum og skipt um lykilorð.
- Hægt er að skoða staði, upplýsingar um þá, myndir og staðsetningu á korti.
- Innskráðir notendur geta skráð heimsóknir og skoðað heimsóknarsögu sína.

## Næstu skref og ókláruð virkni

1. **Vinatengsl:** Bæta við vinabeiðnum og birta aðeins vini notandans í stað þess að birta alla notendur.
2. **Umsagnir og færslur:** Útfæra stofnun, birtingu og eyðingu umsagna eða færslna um staði.
3. **Læk:** Leyfa notendum að líka við færslur eða umsagnir.
4. **Staðir:** Bæta við virkni fyrir notendur til að stofna og breyta stöðum og myndum þeirra.
