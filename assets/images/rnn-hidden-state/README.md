# RNN hidden-state lesson frames

Frames extracted from the published Crotone Academia Lesson 1 master.
Video: https://www.youtube.com/watch?v=OoAe3pIFErw

- seven-inputs-symbolic-weights.png — 108.5 seconds, highlighting B’s seven weights.
- invoice-hidden-state.png — 170.6 seconds, after the invoice update has settled.
- encoder-role.png — 34.5 seconds, encoder representation.

All frames retain the original 1920 × 1080 composition and branding. They are
PNG captures without captions or browser controls. Captions and surrounding
chapter text provide a textual explanation of each diagram.

To regenerate a frame from the original master, use:

```sh
ffmpeg -ss 170.6 -i rnn-tutorial.mp4 -frames:v 1 -update 1 invoice-hidden-state.png
```
