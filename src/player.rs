use crate::map;
use crate::z::ZSync;
use bevy::prelude::*;
use bevy_rapier2d::prelude::*;

const MOUSE_WALKING_SENSITIVITY: f32 = 15.0;
const WALKING_SPEED: f32 = 75.0;

const STEPS: usize = 4;
const OFFSET_DOWN: usize = 0;
const OFFSET_LEFT: usize = STEPS;
const OFFSET_RIGHT: usize = 2 * STEPS;
const OFFSET_UP: usize = 3 * STEPS;

const SPRITE_SHEET: &str = "textures/player.png";
pub const SPRITE_WIDTH: f32 = 12.0;
pub const SPRITE_HEIGHT: f32 = 23.0;
pub const SPRITE_SHEET_PADDING: f32 = 1.0;

const STEP_DURATION_SECONDS: f32 = 0.15;

pub struct PlayerPlugin;

impl Plugin for PlayerPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(Startup, setup).add_systems(Update, system);
    }
}

#[derive(Component, Default)]
pub struct ClickStart(Vec2);

#[derive(Component)]
pub struct StepTimer(Timer);

#[derive(Component)]
pub struct Player;

fn setup(
    mut commands: Commands,
    asset_server: Res<AssetServer>,
    mut layouts: ResMut<Assets<TextureAtlasLayout>>,
) {
    let layout = layouts.add(TextureAtlasLayout::from_grid(
        UVec2::new(
            (SPRITE_WIDTH + SPRITE_SHEET_PADDING * 2.0) as u32,
            (SPRITE_HEIGHT + SPRITE_SHEET_PADDING * 2.0) as u32,
        ),
        STEPS as u32,
        4,
        None,
        None,
    ));

    commands
        .spawn((
            Player,
            ClickStart::default(),
            Transform::from_xyz(map::MAP_WIDTH / 2.0, map::MAP_HEIGHT / 2.0, 0.0),
            Visibility::default(),
            RigidBody::Dynamic,
            GravityScale(0.0),
            LockedAxes::ROTATION_LOCKED,
            Velocity::default(),
            // This collider can be used to detect collisions with the full height of the player
            Collider::capsule(
                Vec2::new(0.0, (SPRITE_HEIGHT - SPRITE_WIDTH) / 2.0),
                Vec2::new(0.0, (SPRITE_WIDTH - SPRITE_HEIGHT) / 2.0),
                SPRITE_WIDTH / 2.0,
            ),
            Sensor,
        ))
        .with_children(|parent| {
            parent.spawn((
                Sprite::from_atlas_image(
                    asset_server.load(SPRITE_SHEET),
                    TextureAtlas { layout, index: 0 },
                ),
                StepTimer(Timer::from_seconds(
                    STEP_DURATION_SECONDS,
                    TimerMode::Repeating,
                )),
                ZSync(-SPRITE_HEIGHT / 2.0),
            ));
            // This collider is used for collision when walking
            parent.spawn((
                Collider::ball(SPRITE_WIDTH / 2.0),
                Transform::from_xyz(0.0, (SPRITE_WIDTH - SPRITE_HEIGHT) / 2.0, 0.0),
            ));
        });
}

pub fn system(
    window: Single<&Window>,
    time: Res<Time>,
    mouse_buttons: Res<ButtonInput<MouseButton>>,
    keyboard_input: Res<ButtonInput<KeyCode>>,
    mut query: Query<(&mut ClickStart, &mut Velocity, &Children)>,
    mut children_query: Query<(&mut StepTimer, &mut Sprite)>,
) {
    for (mut click_start, mut rigid_body_velocity, children) in &mut query {
        for &child in children {
            if let Ok((mut timer, mut sprite)) = children_query.get_mut(child) {
                let Some(atlas) = sprite.texture_atlas.as_mut() else {
                    continue;
                };
                let mut velocity = Vec2::ZERO;

                // get relevant keyboard presses
                let up = keyboard_input.pressed(KeyCode::KeyW)
                    || keyboard_input.pressed(KeyCode::ArrowUp);
                let down = keyboard_input.pressed(KeyCode::KeyS)
                    || keyboard_input.pressed(KeyCode::ArrowDown);
                let left = keyboard_input.pressed(KeyCode::KeyA)
                    || keyboard_input.pressed(KeyCode::ArrowLeft);
                let right = keyboard_input.pressed(KeyCode::KeyD)
                    || keyboard_input.pressed(KeyCode::ArrowRight);

                // if keyboard moving horizonally
                if left ^ right {
                    if left {
                        velocity -= Vec2::X;
                    } else {
                        velocity += Vec2::X;
                    }
                }

                // if keyboard moving vertically
                if up ^ down {
                    if down {
                        velocity -= Vec2::Y;
                    } else {
                        velocity += Vec2::Y;
                    }
                }

                // no input from keyboard, try mouse
                if velocity == Vec2::ZERO
                    && let Some(pos) = window.cursor_position()
                {
                    // Update start click position
                    if mouse_buttons.just_pressed(MouseButton::Left) {
                        click_start.0 = pos;
                    }

                    // Calculate velocity as distance from start click position
                    if mouse_buttons.pressed(MouseButton::Left) {
                        // window coordinates have y pointing down
                        velocity = (pos - click_start.0) * Vec2::new(1.0, -1.0);

                        // scale to screen
                        velocity /= (window.height() * window.height()
                            + window.width() * window.width())
                        .sqrt();

                        // apply sensitivity to create a small circle of control around the first click
                        velocity *= MOUSE_WALKING_SENSITIVITY;
                    }
                }

                // clamp to 1
                if velocity.length() > 1.0 {
                    velocity /= velocity.length()
                }

                // multiply by walking speed
                if velocity.length() > 0.0 {
                    velocity *= WALKING_SPEED;
                }

                // progress time
                timer.0.tick(time.delta());

                // current animation frame
                let mut step_offset = atlas.index % STEPS;
                let mut base_offset = atlas.index - step_offset;

                if timer.0.just_finished() {
                    // take a step
                    if velocity.length() > 0.0 {
                        step_offset += 1;
                        step_offset %= STEPS;
                    } else {
                        step_offset = 0;
                    }
                }

                if velocity.x.abs() > velocity.y.abs() {
                    // moving horizontally
                    if velocity.x > 0.0 {
                        base_offset = OFFSET_RIGHT;
                    } else if velocity.x < 0.0 {
                        base_offset = OFFSET_LEFT;
                    }
                } else {
                    // moving vertically
                    if velocity.y > 0.0 {
                        base_offset = OFFSET_UP;
                    } else if velocity.y < 0.0 {
                        base_offset = OFFSET_DOWN;
                    }
                }

                atlas.index = base_offset + step_offset;

                rigid_body_velocity.linear = velocity;
            }
        }
    }
}
