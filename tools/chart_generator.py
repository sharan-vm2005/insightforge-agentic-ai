from collections import Counter

from reportlab.graphics.shapes import Drawing,String,Rect
from reportlab.graphics.charts.piecharts import Pie
from reportlab.lib import colors


STATUS_COLORS = {
    "supported": colors.HexColor("#16A34A"),
    "unsupported": colors.HexColor("#EA580C"),
    "contradicted": colors.HexColor("#DC2626"),
    "uncertain": colors.HexColor("#CA8A04")
}


def create_verification_chart(claims: list[dict]):
    if not claims:
        return None

    counts = Counter(claim.get("status", "uncertain")
        for claim in claims
    )

    statuses = [
        status
        for status in STATUS_COLORS
        if counts.get(status, 0) > 0
    ]

    if not statuses:
        return None

    drawing = Drawing(450, 180)

    pie = Pie()
    pie.x = 25
    pie.y = 20
    pie.width = 140
    pie.height = 140

    pie.data = [counts[status] for status in statuses]

    for index, status in enumerate(statuses):
        pie.slices[index].fillColor = (
            STATUS_COLORS[status]
        )
        pie.slices[index].strokeColor = (
            colors.white
        )

    drawing.add(pie)
    total = sum(counts.values())
    for index, status in enumerate(statuses):
        y = 140 - index * 28
        count = counts[status]
        percentage = count / total * 100
        drawing.add(
            Rect(
                205,
                y - 3,
                12,
                12,
                fillColor=STATUS_COLORS[status],
                strokeColor=None
            )
        )

        drawing.add(
            String(
                225,
                y,
                f"{status.title()}: "
                f"{count} ({percentage:.1f}%)",
                fontName="Helvetica",
                fontSize=10,
                fillColor=colors.HexColor("#334155")
            )
        )
    return drawing


def create_category_chart(column_name: str,top_values: dict):

    if not top_values:
        return None

    items = sorted(
        top_values.items(),
        key=lambda item: item[1],
        reverse=True
    )[:5]

    maximum = max(
        value for _, value in items
    )

    if maximum <= 0:
        return None

    height = 60 + len(items) * 30
    drawing = Drawing(450, height)
    drawing.add(
        String(
            10,
            height - 18,
            f"Record frequency: {column_name}"[:65],
            fontName="Helvetica-Bold",
            fontSize=11
        )
    )

    for index, (label, value) in enumerate(items):
        y = height - 50 - index * 30
        bar_width = value / maximum * 230
        drawing.add(
            String(
                10,
                y + 4,
                str(label)[:22],
                fontName="Helvetica",
                fontSize=9
            )
        )

        drawing.add(
            Rect(
                150,
                y,
                bar_width,
                15,
                fillColor=colors.HexColor("#6366F1"),
                strokeColor=None
            )
        )

        drawing.add(
            String(
                155 + bar_width,
                y + 4,
                str(value),
                fontName="Helvetica",
                fontSize=9
            )
        )
    return drawing