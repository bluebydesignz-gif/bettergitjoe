# Santa's Reindeer reel

Composition `SantaReindeer` (19.5 s, 1080x1920, 30 fps, cut to 120 BPM).

1. Extract native 720x1280 frames per clip to `<src>/s1..s9/%04d.jpg`. Start times in the raw clip:
   s1 134.8, s2 109.3, s3 0, s4 8, s5 38, s6 44, s7 78, s8 22, s9 96 (seconds).
2. `python3 track_plate.py <src> plate_track.json` tracks the four plate corners in every frame (already saved here).
   Then `python3 grade.py <src> <frames>` puts the black logo plate over the real one, relights, adds snow and the nose glow.
3. Encode the frames to `public/santa/graded.mp4` with `-vf eq=gamma=1.25:contrast=1.06:saturation=1.08`.
4. `python3 mix.py <audio dir> public/santa/mix.wav` builds the sound (needs vo1, cta, h1, h2, boom, whoosh, music as mp3).
5. `npx remotion render src/index.ts SantaReindeer out/<name>.mp4`

The raw footage, `graded.mp4` and `mix.wav` are not in git. The raw footage shows a readable license plate, so keep it out.
