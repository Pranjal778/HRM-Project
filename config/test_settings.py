from .settings import *

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "hrm_test_db",
        "USER": "postgres",
        "PASSWORD": os.environ["LOCAL_POSTGRES_PASSWORD"],
        "HOST": "localhost",
        "PORT": "5432",
        "CONN_MAX_AGE": 0,
        "TEST": {
            "NAME": "test_hrm_test_db",
        },
    }
}
