text-align
=============

:code:`text-align` sets the window's alignment flags to any of the following:

.. code-block:: python

    # wxcss/internals.py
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


How To Use
------------


.. code-block:: css

    Notebook {
        text-align: left;
    }