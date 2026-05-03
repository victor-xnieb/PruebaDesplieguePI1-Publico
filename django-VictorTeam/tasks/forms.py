from django import forms
from django.contrib.auth import get_user_model

from .models import UserRole


class InternalUserRegistrationForm(forms.Form):
    INTERNAL_ROLE_CHOICES = [
        (UserRole.TEACHER, "Profesor"),
        (UserRole.ADMIN, "Administrador"),
    ]

    username = forms.CharField(
        label="Identificador",
        max_length=150,
        required=True,
        error_messages={"required": "Este campo es obligatorio."},
    )
    first_name = forms.CharField(
        label="Nombres",
        max_length=150,
        required=True,
        error_messages={"required": "Este campo es obligatorio."},
    )
    last_name = forms.CharField(
        label="Apellidos",
        max_length=150,
        required=True,
        error_messages={"required": "Este campo es obligatorio."},
    )
    email = forms.EmailField(
        label="Correo electronico",
        required=True,
        error_messages={
            "required": "Este campo es obligatorio.",
            "invalid": "Ingresa un correo electronico valido.",
        },
    )
    role = forms.ChoiceField(
        label="Rol",
        choices=INTERNAL_ROLE_CHOICES,
        required=True,
        error_messages={
            "required": "Selecciona un rol valido.",
            "invalid_choice": "Selecciona un rol valido.",
        },
    )
    password = forms.CharField(
        label="Contrasena",
        required=True,
        widget=forms.PasswordInput,
        error_messages={"required": "Este campo es obligatorio."},
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if get_user_model().objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "Ya existe un usuario registrado con ese correo o identificador."
            )
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Ya existe un usuario registrado con ese correo o identificador."
            )
        return email

    def save(self):
        user = get_user_model().objects.create_user(
            username=self.cleaned_data["username"],
            password=self.cleaned_data["password"],
            first_name=self.cleaned_data["first_name"].strip(),
            last_name=self.cleaned_data["last_name"].strip(),
            email=self.cleaned_data["email"],
        )
        user.is_staff = True
        user.save(update_fields=["is_staff"])
        UserRole.objects.create(user=user, role=self.cleaned_data["role"])
        return user


class PersonalDataUpdateForm(forms.Form):
    first_name = forms.CharField(
        max_length=150,
        required=True,
        error_messages={"required": "Este campo es obligatorio."},
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        error_messages={"required": "Este campo es obligatorio."},
    )
    email = forms.EmailField(
        required=True,
        error_messages={
            "required": "Este campo es obligatorio.",
            "invalid": "Ingresa un correo electronico valido.",
        },
    )
    phone_number = forms.CharField(max_length=20, required=False)
    address = forms.CharField(
        max_length=255,
        required=False,
        error_messages={"required": "Este campo es obligatorio."},
    )
    city = forms.CharField(
        max_length=100,
        required=False,
        error_messages={"required": "Este campo es obligatorio."},
    )
    eps = forms.CharField(max_length=100, required=False)
    emergency_contact = forms.CharField(max_length=255, required=False)

    def __init__(self, *args, target_user, student_profile=None, **kwargs):
        self.target_user = target_user
        self.student_profile = student_profile
        super().__init__(*args, **kwargs)

        if self.student_profile is None:
            for field_name in ["phone_number", "address", "city", "eps", "emergency_contact"]:
                self.fields.pop(field_name)
        else:
            self.fields["phone_number"].required = True
            self.fields["address"].required = True
            self.fields["city"].required = True

        if not self.is_bound:
            self.initial.update(
                {
                    "first_name": self.target_user.first_name,
                    "last_name": self.target_user.last_name,
                    "email": self.target_user.email,
                }
            )
            if self.student_profile is not None:
                self.initial.update(
                    {
                        "phone_number": self.student_profile.phone_number,
                        "address": self.student_profile.address,
                        "city": self.student_profile.city,
                        "eps": self.student_profile.eps,
                        "emergency_contact": self.student_profile.emergency_contact,
                    }
                )

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get("phone_number", "").strip()
        if phone_number and not phone_number.isdigit():
            raise forms.ValidationError(
                "Ingresa un numero de telefono valido de solo digitos."
            )
        return phone_number

    def save(self):
        self.target_user.first_name = self.cleaned_data["first_name"].strip()
        self.target_user.last_name = self.cleaned_data["last_name"].strip()
        self.target_user.email = self.cleaned_data["email"].strip()
        self.target_user.save(update_fields=["first_name", "last_name", "email"])

        if self.student_profile is not None:
            self.student_profile.first_name = self.cleaned_data["first_name"].strip()
            self.student_profile.last_name = self.cleaned_data["last_name"].strip()
            self.student_profile.email = self.cleaned_data["email"].strip()
            self.student_profile.phone_number = self.cleaned_data["phone_number"]
            self.student_profile.address = self.cleaned_data["address"].strip()
            self.student_profile.city = self.cleaned_data["city"].strip()
            self.student_profile.eps = self.cleaned_data["eps"].strip()
            self.student_profile.emergency_contact = self.cleaned_data[
                "emergency_contact"
            ].strip()
            self.student_profile.save()

        return self.target_user
