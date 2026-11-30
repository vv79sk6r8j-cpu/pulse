"""Shared block definitions for both Theory modes."""
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock


class TitledTextBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=False, label="Заголовок")
    body = blocks.RichTextBlock(label="Содержание")


class HeadingBlock(blocks.StructBlock):
    text = blocks.CharBlock(label="Заголовок")
    level = blocks.ChoiceBlock(choices=[("h2", "H2"), ("h3", "H3"), ("h4", "H4")], default="h2")


class FigureBlock(blocks.StructBlock):
    image = ImageChooserBlock(label="Изображение")
    alt = blocks.CharBlock(label="Текстовая альтернатива")
    caption = blocks.CharBlock(required=False, label="Подпись")
    source = blocks.CharBlock(label="Источник")
    license = blocks.CharBlock(label="Лицензия")


class SourceBlock(blocks.StructBlock):
    title = blocks.CharBlock(label="Название")
    url = blocks.URLBlock(label="URL")
    section = blocks.CharBlock(required=False, label="Раздел источника")
    checked_on = blocks.DateBlock(label="Дата сверки")


class ChecklistBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=False, label="Заголовок")
    items = blocks.ListBlock(blocks.CharBlock(), min_num=1, label="Пункты")


class NoticeBlock(TitledTextBlock):
    style = blocks.ChoiceBlock(choices=[("info", "Информация"), ("warning", "Предупреждение"), ("critical", "Критически важно")], default="info")


class TheoryBlocks(blocks.StreamBlock):
    heading = HeadingBlock(label="Заголовок", group="Текст")
    text = blocks.RichTextBlock(label="Текст", group="Текст")
    quote = blocks.BlockQuoteBlock(label="Цитата", group="Текст")
    list = blocks.ListBlock(blocks.CharBlock(), min_num=1, label="Список", group="Текст")
    figure = FigureBlock(label="Иллюстрация", group="Визуализация")
    notice = NoticeBlock(label="Карточка / предупреждение", group="Акценты")
    expandable = TitledTextBlock(label="Раскрываемый блок", group="Структура")
    checklist = ChecklistBlock(label="Чек-лист", group="Алгоритмы")
    source_note = SourceBlock(label="Первоисточник", group="Источники")
    formula = blocks.TextBlock(label="Формула (LaTeX)", group="Научные данные")
