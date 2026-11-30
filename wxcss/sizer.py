"""
Contains code for fancy sizers which wrap the default sizer behaviors
"""

from dataclasses import dataclass
import itertools
from typing import Any, Final, overload

import wx


@dataclass
class CssWrappingSizerData:
    """User data attribute applied to each attribute to make life easier."""

    _DEFAULT_MARGIN: Final[int] = 0

    margin_left: int = _DEFAULT_MARGIN
    margin_right: int = _DEFAULT_MARGIN
    margin_top: int = _DEFAULT_MARGIN
    margin_bottom: int = _DEFAULT_MARGIN

    @property
    def margin(self) -> int:
        return min(
            self.margin_left, self.margin_right, self.margin_top, self.margin_bottom
        )

    @margin.setter
    def margin(self, value: int):
        self.set_margin(value)

    def set_margin(self, value: int):
        self.margin_left = value
        self.margin_right = value
        self.margin_top = value
        self.margin_bottom = value


class CssWrappingSizer(wx.Sizer):
    """A custom sizer which places a single child element
    It adds individual left,right,top, and bottom margins (something not implemented in other sizers)

    If added around a window, you can add padding to that window.
    If added around another sizer, you can implement padding too (around that sizer)!
    """

    __slots__ = (
        "_window",
        "margin_left",
        "margin_right",
        "margin_top",
        "margin_bottom",
    )

    _window: wx.Window | wx.Sizer

    _DEFAULT_MARGIN: Final[int] = 0

    margin_left: int
    margin_right: int
    margin_top: int
    margin_bottom: int

    def __init__(self, _window: wx.Window | wx.Sizer):
        super().__init__()

        self._window = _window
        self.margin_left = CssWrappingSizer._DEFAULT_MARGIN
        self.margin_right = CssWrappingSizer._DEFAULT_MARGIN
        self.margin_top = CssWrappingSizer._DEFAULT_MARGIN
        self.margin_bottom = CssWrappingSizer._DEFAULT_MARGIN

        self.Add(_window)

    def CalcMin(self) -> wx.Size:
        min_size = self.Children[0].CalcMin()
        min_size.x += self.margin_horizontal
        min_size.y += self.margin_vertical

        return min_size

    def RepositionChildren(self, minSize: wx.Size | tuple[int, int]) -> None:
        """
        RepositionChildren(minSize) -> None

        Method which must be overridden in the derived sizer classes.
        """
        size = self.GetSize()
        size.x -= self.margin_horizontal
        size.y -= self.margin_vertical

        position = self.GetPosition()
        position.x += self.margin_left
        position.y += self.margin_top

        self.Children[0].SetDimension(position, size)

    @property
    def margin_horizontal(self) -> int:
        return self.margin_left + self.margin_right

    @margin_horizontal.setter
    def margin_horizontal(self, value):
        self.margin_left, self.margin_right = value

    @property
    def margin_vertical(self) -> int:
        return self.margin_top + self.margin_bottom

    @margin_vertical.setter
    def margin_vertical(self, value):
        self.margin_top, self.margin_bottom = value

    @property
    def margin(self) -> int:
        return min(
            self.margin_top, self.margin_bottom, self.margin_left, self.margin_right
        )

    @margin.setter
    def margin(self, value):
        self.margin_top = value
        self.margin_bottom = value
        self.margin_left = value
        self.margin_right = value

    def RecalcSizes(self) -> None:
        """
        RecalcSizes() -> None

        This is a deprecated version of RepositionChildren()
        """
        return self.RepositionChildren(self.CalcMin())
