use bevy::prelude::*;
use bevy_kira_audio::{Audio, AudioControl};

pub struct MusicPlugin;

impl Plugin for MusicPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup);
    }
}

fn setup(asset_server: Res<AssetServer>, audio: Res<Audio>) {
    audio.play(asset_server.load("sound/theme.ogg")).looped();
}
