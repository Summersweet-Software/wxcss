object-fit
============

This property provides a way to modify the shape flags of a sizer element.

Currently, only these are supported:

.. code-block:: python

    # wxcss/internals.py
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

How To Use
------------

.. code-block:: css

    Notebook {
        object-fit: expand;
    }