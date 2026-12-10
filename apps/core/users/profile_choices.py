"""Shared closed profile choices for system administration and TWIX."""
from django import forms
from .specialties import DEFAULT_SPECIALTY, specialty_choices

# Preserve existing stored labels; Russia first, remaining countries alphabetical.
COUNTRIES = (
    "Россия",
    "Абхазия",
    "Австралия",
    "Австрия",
    "Азербайджан",
    "Албания",
    "Алжир",
    "Ангола",
    "Андорра",
    "Антигуа и Барбуда",
    "Аргентина",
    "Армения",
    "Афганистан",
    "Багамы",
    "Бангладеш",
    "Барбадос",
    "Бахрейн",
    "Беларусь",
    "Белиз",
    "Бельгия",
    "Бенин",
    "Болгария",
    "Боливия",
    "Босния и Герцеговина",
    "Ботсвана",
    "Бразилия",
    "Бруней",
    "Буркина-Фасо",
    "Бурунди",
    "Бутан",
    "Вануату",
    "Ватикан",
    "Великобритания",
    "Венгрия",
    "Венесуэла",
    "Вьетнам",
    "Габон",
    "Гаити",
    "Гайана",
    "Гамбия",
    "Гана",
    "Гватемала",
    "Гвинея",
    "Гвинея-Бисау",
    "Германия",
    "Гондурас",
    "Гренада",
    "Греция",
    "Грузия",
    "Дания",
    "Джибути",
    "Доминика",
    "Доминиканская Республика",
    "ДР Конго",
    "Египет",
    "Замбия",
    "Зимбабве",
    "Израиль",
    "Индия",
    "Индонезия",
    "Иордания",
    "Ирак",
    "Иран",
    "Ирландия",
    "Исландия",
    "Испания",
    "Италия",
    "Йемен",
    "Кабо-Верде",
    "Казахстан",
    "Камбоджа",
    "Камерун",
    "Канада",
    "Катар",
    "Кения",
    "Кипр",
    "Кирибати",
    "Китай",
    "КНДР",
    "Колумбия",
    "Коморы",
    "Конго",
    "Коста-Рика",
    "Кот-д’Ивуар",
    "Куба",
    "Кувейт",
    "Кыргызстан",
    "Лаос",
    "Латвия",
    "Лесото",
    "Либерия",
    "Ливан",
    "Ливия",
    "Литва",
    "Лихтенштейн",
    "Люксембург",
    "Маврикий",
    "Мавритания",
    "Мадагаскар",
    "Малави",
    "Малайзия",
    "Мали",
    "Мальдивы",
    "Мальта",
    "Марокко",
    "Маршалловы Острова",
    "Мексика",
    "Микронезия",
    "Мозамбик",
    "Молдова",
    "Монако",
    "Монголия",
    "Мьянма",
    "Намибия",
    "Науру",
    "Непал",
    "Нигер",
    "Нигерия",
    "Нидерланды",
    "Никарагуа",
    "Новая Зеландия",
    "Норвегия",
    "ОАЭ",
    "Оман",
    "Пакистан",
    "Палау",
    "Палестина",
    "Панама",
    "Папуа — Новая Гвинея",
    "Парагвай",
    "Перу",
    "Польша",
    "Португалия",
    "Руанда",
    "Румыния",
    "Сальвадор",
    "Самоа",
    "Сан-Марино",
    "Сан-Томе и Принсипи",
    "Саудовская Аравия",
    "Северная Македония",
    "Сейшелы",
    "Сенегал",
    "Сент-Винсент и Гренадины",
    "Сент-Китс и Невис",
    "Сент-Люсия",
    "Сербия",
    "Сингапур",
    "Сирия",
    "Словакия",
    "Словения",
    "Соломоновы Острова",
    "Сомали",
    "Судан",
    "Суринам",
    "США",
    "Сьерра-Леоне",
    "Таджикистан",
    "Таиланд",
    "Танзания",
    "Тимор-Лешти",
    "Того",
    "Тонга",
    "Тринидад и Тобаго",
    "Тувалу",
    "Тунис",
    "Туркменистан",
    "Турция",
    "Уганда",
    "Узбекистан",
    "Украина",
    "Уругвай",
    "Фиджи",
    "Филиппины",
    "Финляндия",
    "Франция",
    "Хорватия",
    "Центральноафриканская Республика",
    "Чад",
    "Черногория",
    "Чехия",
    "Чили",
    "Швейцария",
    "Швеция",
    "Шри-Ланка",
    "Эквадор",
    "Экваториальная Гвинея",
    "Эритрея",
    "Эсватини",
    "Эстония",
    "Эфиопия",
    "ЮАР",
    "Южная Корея",
    "Южный Судан",
    "Ямайка",
    "Япония",
)
REGIONS = tuple("""Адыгея|Алтай|Башкортостан|Бурятия|Дагестан|Ингушетия|Кабардино-Балкария|Калмыкия|Карачаево-Черкесия|Карелия|Коми|Крым|Марий Эл|Мордовия|Саха (Якутия)|Северная Осетия — Алания|Татарстан|Тыва|Удмуртия|Хакасия|Чечня|Чувашия|Алтайский край|Забайкальский край|Камчатский край|Краснодарский край|Красноярский край|Пермский край|Приморский край|Ставропольский край|Хабаровский край|Амурская область|Архангельская область|Астраханская область|Белгородская область|Брянская область|Владимирская область|Волгоградская область|Вологодская область|Воронежская область|Ивановская область|Иркутская область|Калининградская область|Калужская область|Кемеровская область — Кузбасс|Кировская область|Костромская область|Курганская область|Курская область|Ленинградская область|Липецкая область|Магаданская область|Московская область|Мурманская область|Нижегородская область|Новгородская область|Новосибирская область|Омская область|Оренбургская область|Орловская область|Пензенская область|Псковская область|Ростовская область|Рязанская область|Самарская область|Саратовская область|Сахалинская область|Свердловская область|Смоленская область|Тамбовская область|Тверская область|Томская область|Тульская область|Тюменская область|Ульяновская область|Челябинская область|Ярославская область|Москва|Санкт-Петербург|Севастополь|Еврейская автономная область|Ненецкий автономный округ|Ханты-Мансийский автономный округ — Югра|Чукотский автономный округ|Ямало-Ненецкий автономный округ|Донецкая Народная Республика|Луганская Народная Республика|Запорожская область|Херсонская область""".split("|"))

class ProfileChoicesMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        vocabularies = {
            "country": [(x, x) for x in COUNTRIES],
            "region": [(x, x) for x in REGIONS],
            "specialty": specialty_choices(),
            "gender": self.instance._meta.get_field("gender").choices,
            "academic_degree": self.instance._meta.get_field("academic_degree").choices,
        }
        for name, choices in vocabularies.items():
            if name not in self.fields:
                continue
            original = self.fields[name]
            choices = [("", "— Не указано —"), *choices]
            old = getattr(self.instance, name, "") if self.instance.pk else ""
            if old and old not in dict(choices):
                choices.append((old, f"{old} (ранее сохранено)"))
            self.fields[name] = forms.ChoiceField(label=original.label,
                required=original.required, choices=choices, help_text=original.help_text,
                disabled=original.disabled, initial=original.initial,
                error_messages=original.error_messages)
        if not self.instance.pk and "specialty" in self.fields:
            if not self.initial.get("specialty"):
                self.initial["specialty"] = DEFAULT_SPECIALTY

    def _get_validation_exclusions(self):
        exclusions = super()._get_validation_exclusions()
        # The form accepts only current choices or this user’s unchanged legacy value.
        # Model choice validation must not reject that already stored value.
        if self.instance.pk:
            for name in ("gender", "academic_degree"):
                if name not in self.fields or name not in self.cleaned_data:
                    continue
                old = getattr(self.instance, name)
                field = self.instance._meta.get_field(name)
                if old and self.cleaned_data[name] == old and old not in dict(field.choices):
                    exclusions.add(name)
        return exclusions

    class Media:
        js = ("pulse/profile-country.js",)

    def clean(self):
        cleaned = super().clean()
        if "region" in self.fields and "country" in self.fields and cleaned.get("country") != "Россия":
            # Preserve an unchanged legacy region, including foreign profiles.
            # An explicitly cleared region remains empty.
            region = cleaned.get("region")
            unchanged = (self.instance.pk and region == self.instance.region
                         and cleaned.get("country") == self.instance.country)
            if region and not unchanged:
                self.add_error("region", "Субъект РФ выбирается только для России.")
        return cleaned
