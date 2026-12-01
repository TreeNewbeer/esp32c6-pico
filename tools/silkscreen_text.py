"""Inspect the plotted stroke font independently of board side and text rotation."""
from itertools import pairwise

import pcbnew as pcb


def legend_text(item):
    # Hair and thin spaces set the printed tracking. Ordinary spaces belong to the label.
    return item.GetText().replace("\u200a", "").replace("\u2009", "")


def visible_text(board):
    layers = (pcb.F_SilkS, pcb.B_SilkS)
    items = [item for item in board.GetDrawings()
             if isinstance(item, pcb.PCB_TEXT) and item.GetLayer() in layers]
    for footprint in board.GetFootprints():
        items.extend(field for field in footprint.GetFields()
                     if field.IsVisible() and field.GetLayer() in layers)
        items.extend(item for item in footprint.GraphicalItems()
                     if isinstance(item, pcb.PCB_TEXT) and item.GetLayer() in layers and item.IsVisible())
    return items


def glyph_metrics(board, item):
    """Return upright ink height, effective stroke width and adjacent glyph gaps, in nm."""
    probe = pcb.PCB_TEXT(board)
    probe.SetLayer(pcb.F_SilkS)
    probe.SetTextSize(item.GetTextSize())
    probe.SetTextThickness(item.GetTextThickness())
    probe.SetItalic(item.IsItalic())
    probe.SetBold(item.IsBold())
    if item.GetFont():
        probe.SetFont(item.GetFont())

    def segments(text):
        probe.SetText(text)
        shape = probe.GetEffectiveTextShape(False)
        pieces = list(shape.GetSubshapes())
        if not all(isinstance(piece, pcb.SHAPE_SEGMENT) for piece in pieces):
            raise ValueError("Expected a stroke font for the physical silkscreen check")
        return [pcb.SEG(piece.GetStart(), piece.GetEnd()) for piece in pieces]

    text = item.GetText()
    strokes = segments(text)
    height = probe.GetEffectiveShape(pcb.F_SilkS).BBox().GetHeight()
    shape = probe.GetEffectiveTextShape(False)
    widths = {piece.GetWidth() for piece in shape.GetSubshapes()}
    if len(widths) != 1:
        raise ValueError("The text must have a uniform measurable stroke width")
    pen = widths.pop()
    groups = []
    offset = 0
    for character in text:
        count = len(segments(character)) if not character.isspace() else 0
        if count:
            groups.append(strokes[offset:offset + count])
        offset += count
    if offset != len(strokes) or not groups:
        raise ValueError("Cannot identify individual plotted glyphs")
    gaps = [min(a.Distance(b) for a in left for b in right) - pen
            for left, right in pairwise(groups)]
    return height, pen, gaps
