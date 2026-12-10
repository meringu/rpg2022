use super::{MAP_HEIGHT, MAP_WIDTH, SPRITE_SIZE};
use bevy::prelude::*;
use rand::RngExt;

const SPRITE_GRASS: &str = "textures/tiles/grass.png";
const SPRITE_TUFT: &str = "textures/tiles/tuft.png";

pub fn setup(mut commands: Commands, asset_server: Res<AssetServer>) {
    let mut rng = rand::rng();

    let grass_handle: Handle<Image> = asset_server.load(SPRITE_GRASS);
    let tuft_handle: Handle<Image> = asset_server.load(SPRITE_TUFT);

    for x in 0..(MAP_WIDTH / SPRITE_SIZE) as u32 {
        for y in 0..(MAP_HEIGHT / SPRITE_SIZE) as u32 {
            let position = Vec2::new(x as f32 + 0.5, y as f32 + 0.5) * SPRITE_SIZE;

            commands.spawn((
                Sprite::from_image(grass_handle.clone()),
                Transform::from_translation(position.extend(0.0)),
            ));

            if rng.random_range(0..5) == 0 {
                commands.spawn((
                    Sprite::from_image(tuft_handle.clone()),
                    Transform::from_translation(position.extend(0.1)),
                ));
            }
        }
    }
}
