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


class PassportSourceBlock(SourceBlock):
    kind = blocks.ChoiceBlock(choices=[("cr", "КР"), ("mr", "МР"), ("paper", "Научная публикация"), ("book", "Учебник"), ("other", "Иной источник")], default="other")
    registry_id = blocks.CharBlock(required=False, label="Реестровый идентификатор")
    approval_year = blocks.IntegerBlock(required=False, min_value=1900, max_value=2100, label="Год утверждения")
    edition = blocks.CharBlock(required=False, label="Редакция документа")
    valid_until = blocks.DateBlock(required=False, label="Срок актуальности")
    next_review = blocks.DateBlock(required=False, label="Следующий пересмотр")
    currency = blocks.ChoiceBlock(choices=[("unknown", "Не проверено"), ("current", "Актуален"), ("superseded", "Заменён"), ("expired", "Истёк срок")], default="unknown", label="Статус актуальности")


class ChecklistBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=False, label="Заголовок")
    items = blocks.ListBlock(blocks.CharBlock(), min_num=1, label="Пункты")


class NoticeBlock(TitledTextBlock):
    style = blocks.ChoiceBlock(choices=[("info", "Информация"), ("warning", "Предупреждение"), ("critical", "Критически важно")], default="info")


class TableBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=False)
    headers = blocks.ListBlock(blocks.CharBlock(), min_num=1)
    rows = blocks.ListBlock(blocks.ListBlock(blocks.CharBlock(), min_num=1), min_num=1)

    def clean(self, value):
        from wagtail.blocks import StructBlockValidationError
        from django.core.exceptions import ValidationError
        result = super().clean(value)
        if any(len(row) != len(result["headers"]) for row in result["rows"]):
            raise StructBlockValidationError(block_errors={"rows": ValidationError("Число ячеек должно совпадать с числом заголовков.")})
        return result


class StepsBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=False)
    steps = blocks.ListBlock(TitledTextBlock(), min_num=1)


class AlgorithmNode(blocks.StructBlock):
    key = blocks.CharBlock(label="Идентификатор шага")
    body = blocks.RichTextBlock(label="Действие или условие")
    branches = blocks.ListBlock(blocks.StructBlock([
        ("condition", blocks.CharBlock()),
        ("target", blocks.CharBlock()),
    ]), required=False)


class AlgorithmBlock(blocks.StructBlock):
    title = blocks.CharBlock(required=False)
    nodes = blocks.ListBlock(AlgorithmNode(), min_num=1)

    def clean(self, value):
        from wagtail.blocks import StructBlockValidationError
        from django.core.exceptions import ValidationError
        result = super().clean(value)
        keys = [node["key"] for node in result["nodes"]]
        if len(set(keys)) != len(keys) or any(branch["target"] not in keys for node in result["nodes"] for branch in node["branches"]):
            raise StructBlockValidationError(block_errors={"nodes": ValidationError("Идентификаторы должны быть уникальными, а переходы — вести к существующим шагам.")})
        return result


class EvidenceBlock(blocks.StructBlock):
    recommendation = blocks.RichTextBlock()
    strength = blocks.CharBlock(required=False, label="УУР по источнику")
    certainty = blocks.CharBlock(required=False, label="УДД по источнику")
    source = SourceBlock()


class MaterialLinkBlock(blocks.StructBlock):
    title = blocks.CharBlock()
    namespace = blocks.ChoiceBlock(choices=[("clinical_content", "Теория"), ("calculators", "Шкалы и расчёты"), ("references", "Справочники"), ("pocus", "POCUS"), ("documents", "Документы")])
    material_id = blocks.IntegerBlock(min_value=1, label="ID материала")
    description = blocks.CharBlock(required=False)


class ChartBlock(blocks.StructBlock):
    title = blocks.CharBlock()
    kind = blocks.ChoiceBlock(choices=[("line", "Линейный"), ("bar", "Столбчатый"), ("scatter", "Точечный")])
    x_label = blocks.CharBlock(label="Ось X и единицы")
    y_label = blocks.CharBlock(label="Ось Y и единицы")
    series = blocks.ListBlock(blocks.StructBlock([
        ("name", blocks.CharBlock()),
        ("points", blocks.ListBlock(blocks.StructBlock([
            ("x", blocks.FloatBlock()),
            ("y", blocks.FloatBlock()),
        ]), min_num=1)),
    ]), min_num=1)
    source = SourceBlock()
    alt = blocks.TextBlock(label="Текстовое описание графика")


class LeafBlocks(blocks.StreamBlock):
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
    table = TableBlock(label="Таблица", group="Структура")
    steps = StepsBlock(label="Пошаговая инструкция", group="Алгоритмы")
    clinical_algorithm = AlgorithmBlock(label="Алгоритм с развилками", group="Алгоритмы")
    gallery = blocks.ListBlock(FigureBlock(), min_num=1, label="Галерея", group="Визуализация")
    video = blocks.StructBlock([("url", blocks.URLBlock()), ("caption", blocks.CharBlock(required=False))], label="Видео", group="Визуализация")
    evidence = EvidenceBlock(label="Уровень доказательности", group="Научные данные")
    material_link = MaterialLinkBlock(label="Связанный материал", group="Интеграции PULSE")

    chart = ChartBlock(label="График", group="Научные данные")


class ContentPanel(blocks.StructBlock):
    title = blocks.CharBlock(label="Заголовок", required=False)
    content = LeafBlocks(min_num=1)


class TheoryBlocks(LeafBlocks):
    group = ContentPanel(label="Группа блоков", group="Структура")
    tabs = blocks.ListBlock(ContentPanel(), min_num=2, label="Вкладки", group="Структура")
    columns = blocks.ListBlock(ContentPanel(), min_num=2, max_num=3, label="Колонки", group="Структура")
    accordion = blocks.ListBlock(ContentPanel(), min_num=1, label="Раскрываемые группы", group="Структура")
