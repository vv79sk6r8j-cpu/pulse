from wagtail.users.forms import UserCreationForm, UserEditForm

from .profile_choices import ProfileChoicesMixin


class PulseUserCreationForm(ProfileChoicesMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = (*UserCreationForm.Meta.fields, "patronymic", "gender", "phone", "telegram", "country", "region", "city", "workplace", "job_title", "specialty", "academic_degree")


class PulseUserEditForm(ProfileChoicesMixin, UserEditForm):
    class Meta(UserEditForm.Meta):
        fields = (*UserEditForm.Meta.fields, "patronymic", "gender", "phone", "telegram", "country", "region", "city", "workplace", "job_title", "specialty", "academic_degree")
