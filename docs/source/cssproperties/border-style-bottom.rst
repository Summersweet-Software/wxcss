border-bottom-style
==================

The :code:`border-bottom-style` property works by setting :py:const:`wx.BOTTOM | wx.BORDER_SIMPLE` flag for the given window.
It currently only supports :code:`px` units.

Supported Styles
------------------
- none
- solid (:py:const:`wx.BORDER_SIMPLE`)

.. admonition:: Warning

    This is mostly work-in-progress and may change a little as time goes on.

How To Use
------------

.. code-block:: css

    TextCtrl {
        border-bottom-style: solid;
    }