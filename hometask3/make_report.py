import json

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer

import plots

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FONT_DIR + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", FONT_DIR + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-M", FONT_DIR + "DejaVuSansMono.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV", boldItalic="DV-B")

BODY = ParagraphStyle("body", fontName="DV", fontSize=9.5, leading=13.5, spaceAfter=6)
H1 = ParagraphStyle("h1", fontName="DV-B", fontSize=15, leading=19, spaceAfter=8, spaceBefore=4)
H2 = ParagraphStyle("h2", fontName="DV-B", fontSize=11.5, leading=15, spaceAfter=5, spaceBefore=8)
CODE = ParagraphStyle("code", fontName="DV-M", fontSize=8, leading=10.5)
CAP = ParagraphStyle("cap", fontName="DV", fontSize=8.5, leading=11, spaceAfter=8)


def pick(data, family, cfg, n):
    return data[family][cfg][n]


def fmt_time(r):
    if r["timeout"]:
        return "более 60 с"
    ms = r["time_ms"]
    if ms >= 1000:
        return ("%.1f с" % (ms / 1000.0)).replace(".", ",")
    if ms >= 10:
        return "%d мс" % round(ms)
    return ("%.1f мс" % ms).replace(".", ",")


def build(results, custom, out_pdf, plots_dir):
    data = plots.load(results)
    cdata = plots.load(custom)
    paths = plots.draw_all(results, plots_dir)
    paths.update(plots.draw_all(custom, plots_dir))

    c4096 = {c: cdata["trap"][c][4096] for c in plots.ORDER}
    c8192 = {c: cdata["trap"][c][8192] for c in plots.ORDER}
    c1024 = {c: cdata["trap"][c][1024] for c in plots.ORDER}
    c2048 = {c: cdata["trap"][c][2048] for c in plots.ORDER}

    story = []
    story.append(Paragraph("Домашнее задание 3. Максимальный поток: PushRelabel и эвристики", H1))

    story.append(Paragraph("1. Что реализовано и как воспроизвести", H2))
    story.append(Paragraph(
        "Всё написано на чистом Python (стандартная библиотека; matplotlib и reportlab нужны только для графиков и "
        "этого отчёта). Готовые функции поиска потока не используются. Файлы: <b>maxflow.py</b> — алгоритм и "
        "восемь конфигураций (каждая из эвристик gap, global, highest-label включается независимо, итого 2<super>3</super> "
        "комбинаций); <b>bench.py</b> — замеры на тестах; <b>gen_graph.py</b> — генератор собственного графа (часть 3); "
        "<b>reference_dinic.py</b> и <b>quick_check.py</b> — независимая проверка на 300 случайных графах и на "
        "собственных тестах; <b>plots.py</b>, <b>make_report.py</b> — графики и отчёт; в папке <b>results</b> — "
        "сырые результаты замеров (одна строка JSON на запуск).", BODY))
    story.append(Preformatted(
        "python quick_check.py\n"
        "python bench.py --tests hometask3/tests --out results/results.jsonl --timeout 60\n"
        "python gen_graph.py --out custom_tests\n"
        "python bench.py --tests custom_tests --out results/custom.jsonl --timeout 60\n"
        "python make_report.py", CODE))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Параметры <b>bench.py</b>: <b>--family</b> (подмножество семейств), <b>--configs</b> (подмножество "
        "конфигураций: none, gap, global, gap+global, hl, hl+gap, hl+global, hl+gap+global), <b>--max-wall</b> "
        "(остановиться после указанного числа секунд; повторный запуск продолжает с того же места). "
        "Каждый ответ сверяется с answers.json, при расхождении скрипт завершается с ошибкой; на всех 24 тестах "
        "найденный поток совпал с эталоном (кроме запусков, прерванных по лимиту).", BODY))
    story.append(Paragraph(
        "Детали реализации и замеров. Вершины с избытком хранятся в стеке (базовая версия — произвольный порядок) "
        "или в корзинах по высоте (highest-label); для каждой вершины хранится текущее ребро. Высоты ограничены "
        "значением |V|; алгоритм останавливается, когда не осталось вершин с избытком и высотой меньше |V|, и "
        "возвращает величину потока — избыток в стоке. Global relabeling — обратный обход в ширину от стока по остаточной сети, "
        "запускается в начале и далее после каждых |V| обычных relabel. Gap — счётчики вершин по высотам и "
        "множества вершин по высотам; при опустевшем уровне все вершины выше него поднимаются на |V|. Время — "
        "только вызов max_flow (включая начальное насыщение рёбер истока, но без чтения файла и построения "
        "графа). Число push включает начальное насыщение рёбер истока; число relabel — только обычные подъёмы "
        "(без global и gap). Запуск прерывается по истечении 60 с; если конфигурация не уложилась в минуту на "
        "графе меньшего размера, на бо́льших графах того же семейства она не запускалась (на графиках — "
        "крестик на уровне 60 с).", BODY))

    story.append(PageBreak())
    story.append(Paragraph("2. Замеры на 24 открытых тестах", H2))
    names = {
        "genrmf_long": "genrmf_long",
        "rlg_wide": "rlg_wide",
        "ac": "ac",
        "ak": "ak",
        "vision_grid": "vision_grid",
    }
    order = ["ac", "ak", "genrmf_long", "rlg_wide", "vision_grid"]
    for i, fam in enumerate(order):
        img = Image(paths[fam], width=17.5 * cm, height=17.5 * cm * 4.3 / 14)
        story.append(KeepTogether([img, Spacer(1, 4)]))
        if i in (2, 4):
            story.append(PageBreak())

    gr = data["genrmf_long"]
    rl = data["rlg_wide"]
    ac = data["ac"]
    ak = data["ak"]
    vg = data["vision_grid"]
    ng, nr, na, nk, nv = max(gr["none"]), max(rl["none"]), max(ac["none"]), max(ak["none"]), max(vg["none"])
    story.append(Paragraph("Комментарии и вывод", H2))
    p1 = (
        "Без эвристик алгоритм быстро становится непригодным: на genrmf_long он не укладывается в минуту уже при "
        "|V| = %d (на |V| = %d — %s), на rlg_wide — при |V| = %d (на |V| = %d — %s). "
        "Эвристика gap даёт ускорение в десятки раз на ac (|V| = %d: %s против %s), rlg_wide и genrmf_long и "
        "до сотен раз на vision_grid (|V| = %d: %s против %s): избыток, который не может дойти до стока, без неё "
        "циркулирует, пока высоты не дорастут до |V|, а gap отсекает его сразу. Global relabeling один даёт "
        "ускорение в десятки раз на больших графах genrmf_long и rlg_wide и в 5 раз на ac, но на vision_grid слегка вредит "
        "(%s против %s без эвристик): метки там и так почти точны, и обход графа лишь добавляет работу. "
        "Выбор вершины с наибольшей высотой (highest-label) сам по себе почти ничего не меняет (время и числа "
        "операций близки к варианту без эвристик), но вместе с gap и global сокращает число push примерно в 5–6 "
        "раз на слоистых графах (genrmf_long, |V| = %d: %s → %s; rlg_wide, |V| = %d: %s → %s) и время в 3–4 раза. "
        "Тест ak — трудный случай для всех эвристик: gap там почти не срабатывает и только добавляет накладные "
        "расходы, а global даёт выигрыш около 20%% (|V| = %d: %s против %s)."
    ) % (
        8200, 4096, fmt_time(gr["none"][4096]), 16386, 8194, fmt_time(rl["none"][8194]),
        na, fmt_time(ac["gap"][na]), fmt_time(ac["none"][na]),
        nv, fmt_time(vg["gap"][nv]), fmt_time(vg["none"][nv]),
        fmt_time(vg["global"][nv]), fmt_time(vg["none"][nv]),
        ng, "{:,}".format(gr["gap+global"][ng]["pushes"]).replace(",", " "),
        "{:,}".format(gr["hl+gap+global"][ng]["pushes"]).replace(",", " "),
        nr, "{:,}".format(rl["gap+global"][nr]["pushes"]).replace(",", " "),
        "{:,}".format(rl["hl+gap+global"][nr]["pushes"]).replace(",", " "),
        nk, fmt_time(ak["global"][nk]), fmt_time(ak["none"][nk]),
    )
    p2 = (
        "Вывод: лучшая в целом комбинация — highest-label + gap + global: на genrmf_long и rlg_wide она быстрее "
        "остальных (на rlg_wide при |V| = %d — %s, у ближайшей конкурентки gap + global — %s), на ac и "
        "vision_grid совпадает с лучшими (дают выигрыш прежде всего gap), на ak уступает только global и "
        "highest-label + global примерно на 10%%. Gap — самая полезная отдельная эвристика, global ценен на "
        "слоистых и «длинных» графах, highest-label раскрывается только в паре с ними."
    ) % (nr, fmt_time(rl["hl+gap+global"][nr]), fmt_time(rl["gap+global"][nr]))
    story.append(Paragraph(p1, BODY))
    story.append(Paragraph(p2, BODY))

    story.append(Spacer(1, 10))
    story.append(Paragraph("3. Собственный граф: «ловушка» для избытка", H2))
    p3 = (
        "Граф из n вершин (gen_graph.py, ключ --seed задаёт случайность): исток s, сток t, «полезная» часть из "
        "примерно 10%% вершин — слои по 4 вершины, каждая вершина слоя соединена с двумя вершинами следующего "
        "слоя, последний слой ведёт в t, — и «ловушка» из остальных ≈90%% вершин: случайный орграф со степенью "
        "исхода 4 и ёмкостями до 10<super>6</super>, из которого нет ни одного ребра ни в t, ни в полезную часть. "
        "Исток и вершины полезной части отправляют в ловушку много потока (ёмкость рёбер истока 10<super>6</super>). "
        "Этот поток никогда не дойдёт до стока, но алгоритм без эвристик этого не знает: избыток много раз "
        "обходит циклы внутри ловушки, пока высоты всех её вершин по шагу не дорастут до |V|, то есть порядка |V|² "
        "подъёмов. Global relabeling при первом же обходе от стока видит, что ловушка недостижима, и сразу "
        "ставит ей высоту |V|, а gap срабатывает, как только опустеет первый уровень после начала подъёмов. "
        "Результаты (график ниже, ответ каждого запуска сверен с независимой реализацией Диница): без эвристик "
        "время растёт квадратично — %s при |V| = 1024, %s при 2048, %s при 4096 (%s relabel), при 8192 запуск "
        "прерван по лимиту в минуту; с gap — %s на |V| = 4096 и %s на 8192, с global — %s и %s, с gap + global — "
        "%s и %s (на 4096 всего %s relabel против %s без эвристик), то есть ускорение в сотни — десятки "
        "тысяч раз; highest-label без других эвристик не помогает (%s на 4096), а в сочетании с gap и global даёт "
        "тот же результат, что и gap + global."
    ) % (
        fmt_time(c1024["none"]), fmt_time(c2048["none"]), fmt_time(c4096["none"]),
        "{:,}".format(c4096["none"]["relabels"]).replace(",", " "),
        fmt_time(c4096["gap"]), fmt_time(c8192["gap"]),
        fmt_time(c4096["global"]), fmt_time(c8192["global"]),
        fmt_time(c4096["gap+global"]), fmt_time(c8192["gap+global"]),
        "{:,}".format(c4096["gap+global"]["relabels"]).replace(",", " "),
        "{:,}".format(c4096["none"]["relabels"]).replace(",", " "),
        fmt_time(c4096["hl"]),
    )
    story.append(Paragraph(p3, BODY))
    img = Image(paths["trap"], width=17.5 * cm, height=17.5 * cm * 4.3 / 14)
    story.append(img)

    doc = SimpleDocTemplate(out_pdf, pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                            topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                            title="Домашнее задание 3: PushRelabel", author="Гайворонский Игорь Алексеевич")
    doc.build(story)


if __name__ == "__main__":
    build("results/results.jsonl", "results/custom.jsonl", "report.pdf", "plots")
