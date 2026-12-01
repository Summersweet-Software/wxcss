from typing import NamedTuple, Protocol

from cssutils.css import (
    CSSStyleRule,
    ColorValue,
    DimensionValue,
    Property,
    PropertyValue,
    Value,
)
import wx

from wxcss.sizer import CssWrappingSizer


class CustomizedCSSElementClass(Protocol):
    """A class with a customized CSS element selector name"""

    __css_element_name__: str


class WidgetWithCSSClasses(Protocol):
    """A widget containing multiple css classes."""

    __css_classes__: list[str]


def get_css_element_name(cls: CustomizedCSSElementClass | type) -> str:
    """Get the element name used for CSS selectors"""
    if hasattr(cls, "__css_element_name__"):
        return cls.__css_element_name__
    return getattr(cls, "__name__")


def get_css_element_names(cls: CustomizedCSSElementClass | type) -> list[str]:
    """Get all element names used for CSS selectors"""
    return [
        get_css_element_name(cls),
        *(get_css_element_name(base) for base in cls.mro()),
    ]


def get_css_classes(window: WidgetWithCSSClasses | wx.Window) -> list[str]:
    """get all css classes on a widget"""
    if hasattr(window, "__css_classes__"):
        return getattr(window, "__css_classes__")
    return []


def all_classes_match(
    incoming_classes, window: WidgetWithCSSClasses | wx.Window
) -> bool:
    """Checks if all incoming_classes are found on a wx.Window object."""
    return all(incoming in get_css_classes(window) for incoming in incoming_classes)


def find_sizer_item(sizer: wx.Sizer, window: wx.Window):
    for c, item in enumerate(sizer.Children):
        if item.IsWindow() and item.GetWindow().Id == window.Id:
            yield c, item
        if (
            item.IsSizer()
            and isinstance(item.Sizer, CssWrappingSizer)
            and isinstance(item.Sizer._window, wx.Window)
            and item.Sizer._window.Id == window.Id
        ):
            yield c, item


def apply_margin_sizer(window: wx.Window, sizer: wx.Sizer) -> CssWrappingSizer | None:
    children = sizer.GetChildren()
    for c, item in enumerate(children):
        if item.IsWindow() and item.GetWindow().Id == window.Id:
            window = item.GetWindow()
            flags = item.GetFlag()
            proportion = item.GetProportion()
            border = item.GetBorder()
            sizer.Remove(c)
            new_item = CssWrappingSizer(window)
            sizer.Insert(c, new_item, proportion, flags, border)
            return new_item
        if (
            item.IsSizer()
            and isinstance(item.Sizer, CssWrappingSizer)
            and isinstance(item.Sizer._window, wx.Window)
            and item.Sizer._window.Id == window.Id
        ):
            return item.Sizer

    return None


_FONT_WEIGHTS_MAP = {
    "normal": wx.FONTWEIGHT_NORMAL,
    "bold": wx.FONTWEIGHT_BOLD,
    "bolder": wx.FONTWEIGHT_EXTRABOLD,
    "extra-bold": wx.FONTWEIGHT_EXTRABOLD,
    "light": wx.FONTWEIGHT_LIGHT,
    "lighter": wx.FONTWEIGHT_EXTRALIGHT,
    "extra-light": wx.FONTWEIGHT_EXTRALIGHT,
    "heavy": wx.FONTWEIGHT_HEAVY,
    "heavier": wx.FONTWEIGHT_EXTRAHEAVY,
    "extra-heavy": wx.FONTWEIGHT_EXTRAHEAVY,
}

_FONT_STYLE_MAP = {
    "normal": wx.FONTSTYLE_NORMAL,
    "oblique": wx.FONTSTYLE_SLANT,
    "italic": wx.FONTSTYLE_ITALIC,
}

_ALIGNMENT_MAP = {
    "start": wx.ALIGN_LEFT,
    "end": wx.ALIGN_RIGHT,
    "center": wx.ALIGN_CENTER,
    "centre": wx.ALIGN_CENTER,
    "left": wx.ALIGN_LEFT,
    "right": wx.ALIGN_RIGHT,
    "top": wx.ALIGN_TOP,
    "bottom": wx.ALIGN_BOTTOM,
    "center-horizontal": wx.ALIGN_CENTER_HORIZONTAL,
    "center-vertical": wx.ALIGN_CENTER_VERTICAL,
    "centre-horizontal": wx.ALIGN_CENTER_HORIZONTAL,
    "centre-vertical": wx.ALIGN_CENTER_VERTICAL,
}

_OBJECT_FIT_MAP = {
    "cover": wx.EXPAND,
    "expand": wx.EXPAND,
    "contain": wx.SHAPED,
    "shaped": wx.SHAPED,
    "min": wx.FIXED_MINSIZE,
    "minsize": wx.FIXED_MINSIZE,
    "fixed": wx.FIXED_MINSIZE,
    "reserve": wx.RESERVE_SPACE_EVEN_IF_HIDDEN,
    "maximize": wx.RESERVE_SPACE_EVEN_IF_HIDDEN,
}


class WxCssAutoCreated(NamedTuple):
    created_for: wx.Window


class ApplicationFunctions:
    """A Namespace containing all functions used for application if properties"""

    @staticmethod
    def simple_application_spec(*spec: type[Value]):
        def decorator(func):
            def wrapper(window: wx.Window, value: PropertyValue):
                if value.length != len(spec):
                    raise ValueError(value)
                for value_item, spec_item in zip(value, spec):
                    if not isinstance(value_item, spec_item):
                        raise TypeError(value_item, "Expected", spec_item)

                return func(window, tuple(value))

            return wrapper

        return decorator

    @simple_application_spec(ColorValue)
    @staticmethod
    def apply_background_color(window: wx.Window, value: tuple[ColorValue]):
        window.SetBackgroundColour(
            wx.Colour(
                int(value[0].red),
                int(value[0].green),
                int(value[0].blue),
                alpha=int(value[0].alpha),
            )
        )

    @simple_application_spec(ColorValue)
    @staticmethod
    def apply_foreground_color(window: wx.Window, value: tuple[ColorValue]):
        window.SetForegroundColour(
            wx.Colour(
                int(value[0].red),
                int(value[0].green),
                int(value[0].blue),
                alpha=int(value[0].alpha),
            )
        )

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_font_size(window: wx.Window, value: tuple[DimensionValue]):
        css_size = value[0]

        if css_size.dimension == "pt":
            font = window.GetFont()
            font.SetPointSize(int(css_size.value))
            window.SetFont(font)
        elif css_size.dimension == "px":
            font = window.GetFont()
            font.SetPixelSize((0, css_size.value))
            window.SetFont(font)
        else:
            raise TypeError(css_size, "Expected value in pt or px units")

    @simple_application_spec(Value)
    @staticmethod
    def apply_font_weight(window: wx.Window, value: tuple[Value]):
        css_weight = value[0]

        if css_weight.value not in _FONT_WEIGHTS_MAP.keys():
            raise ValueError(css_weight)

        font = window.GetFont()
        font.SetWeight(_FONT_WEIGHTS_MAP[css_weight.value])
        window.SetFont(font)

    @simple_application_spec(Value)
    @staticmethod
    def apply_font_family(window: wx.Window, value: tuple[Value]):
        css_family = value[0]

        font = window.GetFont()
        font.SetFaceName(css_family.value)
        window.SetFont(font)

    @simple_application_spec(Value)
    @staticmethod
    def apply_font_style(window: wx.Window, value: tuple[Value]):
        css_style = value[0]

        if css_style.value not in _FONT_STYLE_MAP.keys():
            raise ValueError(css_style)

        font = window.GetFont()
        font.SetStyle(_FONT_STYLE_MAP[css_style.value])
        window.SetFont(font)

    @staticmethod
    def apply_text_decoration(window: wx.Window, value: PropertyValue):
        font = window.GetFont()
        for deco in value:
            if deco.value == "none":
                font.SetUnderlined(False)
                font.SetStrikethrough(False)
            if deco.value == "underline":
                font.SetUnderlined(True)
            if deco.value == "line-through":
                font.SetStrikethrough(True)
        window.SetFont(font)

    @simple_application_spec(Value)
    @staticmethod
    def apply_content(window: wx.Window, value: tuple[Value]) -> bool:
        """Applies "content" to various widgets. Can be hijacked to support more widget types.
        Returns :py:const:`True` if the widget was already handled."""
        match window:
            case wx.StaticText():
                window.SetLabelText(value[0].value)
            case wx.TextCtrl():
                window.SetValue(value[0].value)
            case wx.Button():
                window.SetLabelText(value[0].value)
            case _:
                return False
        return True

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_margin(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().Sizer
        if sizer is None:
            return

        if (new_sizer := apply_margin_sizer(window, sizer)) is not None:
            new_sizer.margin = value[0].value

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_margin_left(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().Sizer
        if sizer is None:
            return

        if (new_sizer := apply_margin_sizer(window, sizer)) is not None:
            new_sizer.margin_left = value[0].value

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_margin_right(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().Sizer
        if sizer is None:
            return

        if (new_sizer := apply_margin_sizer(window, sizer)) is not None:
            new_sizer.margin_right = value[0].value

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_margin_top(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().Sizer
        if sizer is None:
            return

        if (new_sizer := apply_margin_sizer(window, sizer)) is not None:
            new_sizer.margin_top = value[0].value

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_margin_bottom(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().Sizer
        if sizer is None:
            return

        if (new_sizer := apply_margin_sizer(window, sizer)) is not None:
            new_sizer.margin_bottom = value[0].value

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_padding(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        sizer = window.GetSizer()
        if sizer is None:
            return

        new_sizer = CssWrappingSizer(sizer)
        new_sizer.margin = value[0].value
        window.SetSizer(new_sizer, deleteOld=False)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_padding_left(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        sizer = window.GetSizer()
        if sizer is None:
            return

        new_sizer = CssWrappingSizer(sizer)
        new_sizer.margin_left = value[0].value
        window.SetSizer(new_sizer, deleteOld=False)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_padding_right(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        sizer = window.GetSizer()
        if sizer is None:
            return

        new_sizer = CssWrappingSizer(sizer)
        new_sizer.margin_right = value[0].value
        window.SetSizer(new_sizer, deleteOld=False)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_padding_top(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        sizer = window.GetSizer()
        if sizer is None:
            return

        new_sizer = CssWrappingSizer(sizer)
        new_sizer.margin_top = value[0].value
        window.SetSizer(new_sizer, deleteOld=False)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_padding_bottom(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        sizer = window.GetSizer()
        if sizer is None:
            return

        new_sizer = CssWrappingSizer(sizer)
        new_sizer.margin_bottom = value[0].value
        window.SetSizer(new_sizer, deleteOld=False)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_max_width(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        window.SetMaxSize(wx.Size(value[0].value, window.GetMaxHeight()))

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_max_height(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        window.SetMaxSize(wx.Size(window.GetMaxWidth(), value[0].value))

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_min_width(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        window.SetMinSize(wx.Size(value[0].value, window.GetMinHeight()))

    @staticmethod
    def apply_min_height(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        window.SetMinSize(wx.Size(window.GetMinWidth(), value[0].value))

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_width(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        # x, y = window.GetPositionTuple()
        window.SetSize(value[0].value, window.GetSize().Height)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_height(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")
        # x, y = window.GetPositionTuple()
        window.SetSize(window.GetSize().Width, value[0].value)

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_border_width(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension != "px":
            raise TypeError(value[0].value, "Expected value in px units")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().GetSizer()
        if sizer is None:
            return

        for c, item in find_sizer_item(sizer, window):
            item.SetBorder(value[0].value)
            break

    @simple_application_spec(Value)
    @staticmethod
    def apply_border_style(window: wx.Window, value: tuple[Value]):
        if value[0].value == "none":
            window.SetWindowStyleFlag(window.GetWindowStyleFlag() & ~(wx.ALL))
        else:
            window.SetWindowStyleFlag(
                window.GetWindowStyleFlag() | wx.SIMPLE_BORDER | wx.ALL
            )

    @simple_application_spec(Value)
    @staticmethod
    def apply_border_top_style(window: wx.Window, value: tuple[Value]):
        if value[0].value == "none":
            window.SetWindowStyleFlag(window.GetWindowStyleFlag() & ~(wx.TOP))
        else:
            window.SetWindowStyleFlag(
                window.GetWindowStyleFlag() | wx.SIMPLE_BORDER | wx.TOP
            )

    @simple_application_spec(Value)
    @staticmethod
    def apply_border_bottom_style(window: wx.Window, value: tuple[Value]):
        if value[0].value == "none":
            window.SetWindowStyleFlag(window.GetWindowStyleFlag() & ~(wx.BOTTOM))
        else:
            window.SetWindowStyleFlag(
                window.GetWindowStyleFlag() | wx.SIMPLE_BORDER | wx.BOTTOM
            )

    @simple_application_spec(Value)
    @staticmethod
    def apply_border_left_style(window: wx.Window, value: tuple[Value]):
        if value[0].value == "none":
            window.SetWindowStyleFlag(window.GetWindowStyleFlag() & ~(wx.LEFT))
        else:
            window.SetWindowStyleFlag(
                window.GetWindowStyleFlag() | wx.SIMPLE_BORDER | wx.LEFT
            )

    @simple_application_spec(Value)
    @staticmethod
    def apply_border_right_style(window: wx.Window, value: tuple[Value]):
        if value[0].value == "none":
            window.SetWindowStyleFlag(window.GetWindowStyleFlag() & ~(wx.RIGHT))
        else:
            window.SetWindowStyleFlag(
                window.GetWindowStyleFlag() | wx.SIMPLE_BORDER | wx.RIGHT
            )

    @simple_application_spec(DimensionValue)
    @staticmethod
    def apply_flex(window: wx.Window, value: tuple[DimensionValue]):
        if value[0].dimension is not None:
            raise TypeError(value[0].value, "Expected raw number")

        if window.GetParent() is None:
            return
        sizer = window.GetParent().GetSizer()
        if sizer is None:
            return

        for c, item in find_sizer_item(sizer, window):
            item.SetProportion(value[0].value)

    @simple_application_spec(Value)
    @staticmethod
    def apply_align_self(window: wx.Window, value: tuple[Value]):
        if window.GetParent() is None:
            return
        sizer = window.GetParent().GetSizer()
        if sizer is None:
            return

        if value[0].value not in _ALIGNMENT_MAP.keys():
            raise ValueError("Invalid align-self value.")

        for c, item in find_sizer_item(sizer, window):
            item.SetFlag(item.Flag & ~(wx.ALIGN_MASK) | _ALIGNMENT_MAP[value[0].value])

    @simple_application_spec(Value)
    @staticmethod
    def apply_text_align(window: wx.Window, value: tuple[Value]):
        if value[0].value not in _ALIGNMENT_MAP.keys():
            raise ValueError("Invalid text-align value.")

        if value[0].value == "none":
            window.SetWindowStyleFlag(window.GetWindowStyleFlag() & ~(wx.ALIGN_MASK))
        else:
            window.SetWindowStyleFlag(
                window.GetWindowStyleFlag() & ~(wx.ALIGN_MASK)
                | _ALIGNMENT_MAP[value[0].value]
            )

    @simple_application_spec(Value)
    @staticmethod
    def apply_object_fit(window: wx.Window, value: tuple[Value]):
        sizer = window.GetParent().GetSizer()
        if sizer is None:
            return

        if value[0].value not in _OBJECT_FIT_MAP.keys():
            raise ValueError("Invalid object-fit value.")

        mask = (
            wx.EXPAND | wx.SHAPED | wx.FIXED_MINSIZE | wx.RESERVE_SPACE_EVEN_IF_HIDDEN
        )

        for c, item in find_sizer_item(sizer, window):
            if value[0].value == "none":
                item.SetFlag(item.GetFlag() & ~(mask))
            else:
                item.SetFlag(item.GetFlag() & ~(mask) | _OBJECT_FIT_MAP[value[0].value])

    _mapping = {
        "background-color": apply_background_color,
        "color": apply_foreground_color,
        "font-size": apply_font_size,
        "font-weight": apply_font_weight,
        "font-family": apply_font_family,
        "font-style": apply_font_style,
        "text-decoration": apply_text_decoration,
        "content": apply_content,
        "margin": apply_margin,
        "margin-left": apply_margin_left,
        "margin-right": apply_margin_right,
        "margin-top": apply_margin_top,
        "margin-bottom": apply_margin_bottom,
        "padding": apply_padding,
        "padding-left": apply_padding_left,
        "padding-right": apply_padding_right,
        "padding-top": apply_padding_top,
        "padding-bottom": apply_padding_bottom,
        "max-width": apply_max_width,
        "max-height": apply_max_height,
        "min-width": apply_min_width,
        "min-height": apply_min_height,
        "width": apply_width,
        "height": apply_height,
        "border-width": apply_border_width,
        "border-style": apply_border_style,
        "border-top-style": apply_border_top_style,
        "border-bottom-style": apply_border_bottom_style,
        "border-left-style": apply_border_left_style,
        "border-right-style": apply_border_right_style,
        "flex": apply_flex,
        "align-self": apply_align_self,
        "text-align": apply_text_align,
        "object-fit": apply_object_fit,
    }


def apply_css_rule(rule: CSSStyleRule, window: wx.Window):
    property: Property
    for property in rule.style:
        if property.name not in ApplicationFunctions._mapping.keys():
            continue
        ApplicationFunctions._mapping[property.name](window, property.propertyValue)
