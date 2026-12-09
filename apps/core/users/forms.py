from wagtail.users.forms import UserCreationForm, UserEditForm

from .profile_choices import ProfileChoicesMixin


class PulseUserCreationForm(ProfileChoicesMixin, UserCreationForm):
    pass


class PulseUserEditForm(ProfileChoicesMixin, UserEditForm):
    pass
