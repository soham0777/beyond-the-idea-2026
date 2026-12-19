# Photo to lamp

A lithophane is a thin printed sheet. Dark parts of the photo are thick, light parts are thin. With a light behind it, the photo appears.

```
pip install numpy pillow
python lithophane.py photo.jpg lamp.stl "For Baba|14 years later"
```

You get `lamp.stl`, a round shade 100 mm wide and 150 mm tall, with the words on the back. The script also checks that the shape has no holes, and prints the weight, the time and the cost.

**Just want to see it?** [Try it in your browser](https://soham0777.github.io/beyond-the-idea-2026/aathvan/). Your photo stays on your device.

## The gifts for our guests

Those were flat panels with the portrait, made at [lithophanemaker.com](https://lithophanemaker.com), in an orange frame we drew ourselves. What we learned:

- White plastic only for the panel, printed standing up, at 100% infill.
- 0.12 mm layers. Thicker layers show as lines across the face.
- Choose a photo with a clear face and a plain background. This matters more than any setting.
- Both gifts fit on one small plate. The slicer said 7 hours and 1 minute, and 65.6 g.
- Start the print the evening before, not on the morning of the event.
