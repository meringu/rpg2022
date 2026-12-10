use crate::map;
use crate::player;
use bevy::{prelude::*, transform::TransformSystems};

const CAMERA_PADDING: f32 = 48.0;
const DIAGONAL_PIXELS: f32 = 400.0;

#[derive(Component)]
struct GameCamera;

pub struct GameCameraPlugin;

impl Plugin for GameCameraPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup).add_systems(
            PostUpdate,
            position_camera.before(TransformSystems::Propagate),
        );
    }
}

fn calculate_zoom(x: f32, y: f32) -> f32 {
    let mut scale = (x * x + y * y).sqrt() / DIAGONAL_PIXELS;

    // Scale up in multiples of 1 unless the window is very small
    if scale > 2.0 {
        scale = scale.floor();
    } else if scale > 1.5 {
        scale = 1.5;
    } else if scale > 1.0 {
        scale = 1.0;
    }

    scale
}

fn position_camera(
    window: Single<&Window>,
    players: Query<&Transform, (With<player::Player>, Without<GameCamera>)>,
    mut cameras: Query<&mut Transform, With<GameCamera>>,
) {
    let scale = calculate_zoom(window.width(), window.height());

    // player position
    let mut pos = Vec3::ZERO;
    for transform in &players {
        pos = transform.translation;
    }

    for mut cam in &mut cameras {
        cam.scale = Vec3::splat(1.0 / scale);
        cam.scale.z = 1.0;

        // move camera if player out of bounds
        let horizonal_bound =
            window.width() / 2.0 - (player::SPRITE_WIDTH / 2.0 + CAMERA_PADDING) * scale;

        // clip right
        if (pos.x - cam.translation.x) * scale > horizonal_bound {
            cam.translation.x = pos.x - horizonal_bound / scale;
        }

        // clip left
        if (pos.x - cam.translation.x) * scale < -horizonal_bound {
            cam.translation.x = pos.x + horizonal_bound / scale;
        }

        let vertical_bound =
            window.height() / 2.0 - (player::SPRITE_HEIGHT / 2.0 + CAMERA_PADDING) * scale;

        // clip top
        if (pos.y - cam.translation.y) * scale > vertical_bound {
            cam.translation.y = pos.y - vertical_bound / scale;
        }

        // clip bottom
        if (pos.y - cam.translation.y) * scale < -vertical_bound {
            cam.translation.y = pos.y + vertical_bound / scale;
        }

        // move camera if map out of bounds
        let map_width = map::MAP_WIDTH;
        let window_half_width = window.width() / scale / 2.0;
        // clip right
        if cam.translation.x + window_half_width > map_width {
            cam.translation.x = map_width - window_half_width;
        }
        // clip left
        if cam.translation.x < window_half_width {
            cam.translation.x = window_half_width;
        }

        let map_height = map::MAP_HEIGHT;
        let window_half_height = window.height() / scale / 2.0;
        // clip top
        if cam.translation.y + window_half_height > map_height {
            cam.translation.y = map_height - window_half_height;
        }
        // clip bottom
        if cam.translation.y < window_half_height {
            cam.translation.y = window_half_height;
        }
    }
}

fn setup(mut commands: Commands) {
    commands.spawn((
        Camera2d,
        Transform::from_xyz(map::MAP_WIDTH / 2.0, map::MAP_HEIGHT / 2.0, 0.0),
        GameCamera,
    ));
}
