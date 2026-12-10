use bevy::{prelude::*, transform::TransformSystems};

#[derive(Component, Default)]
pub struct ZSync(pub f32);

pub struct ZPlugin;

impl Plugin for ZPlugin {
    fn build(&self, app: &mut App) {
        app.add_systems(PostUpdate, system.before(TransformSystems::Propagate));
    }
}

fn system(mut query: Query<(&mut Transform, &GlobalTransform, &ZSync)>) {
    for (mut transform, global, z) in &mut query {
        transform.translation.z =
            (transform.translation.y - global.translation().y - z.0) / 1000.0 + 10.0;
    }
}
