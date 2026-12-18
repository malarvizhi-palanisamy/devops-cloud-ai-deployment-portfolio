def verify_user(username):


    allowed_users=[

        "admin",

        "engineer"

    ]


    if username in allowed_users:

        return True


    return False
