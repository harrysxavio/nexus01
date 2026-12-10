# Sprite-First Animation Lab · MVP milestone 01

Open NEXUS Studio and choose **Animation Lab**. This is a visual review tool for the real, hash-pinned previews listed in `manifest-sprite-first-v001.json`; it is not an autonomous activity simulator and does not approve artwork for gameplay.

The server resolves every entry by the exact source path and SHA-256 against its existing catalog, then verifies the declared dimensions and frame count. It serves the original file and extracts GIF frames on demand to the existing private thumbnail cache. It does not write to Drive or alter source assets.

The manifest covers Tovan movement and activity previews, Santuario v002 day/night, and existing Santuario activity composites. These GIFs have no transparency metadata; the checkerboard/light/dark control changes the area behind the opaque source image and must not be read as an alpha preview. Full-screen activity GIFs are raster compositions, not independently editable layers.

Review state is copied from the referenced source manifests. In particular, “source approved export pilot” does not imply approval of the animation in the game. Rain, fire, particles, autonomy, Guide suggestions, portraits and gameplay integration remain outside this milestone.
