use std::collections::HashSet;

use crate::player::Player;
use bevy::prelude::*;
use bevy_rapier2d::prelude::*;

#[derive(Message, Debug)]
pub enum DoorMessage {
    EnteredDoorRange(usize),
    LeftDoorRange(usize),
}

#[derive(Component)]
pub struct Door(pub usize);

pub struct DoorPlugin;

impl Plugin for DoorPlugin {
    fn build(&self, app: &mut App) {
        app.add_message::<DoorMessage>()
            .add_systems(Update, (system, display_messages).chain());
    }
}

fn display_messages(mut door_messages: MessageReader<DoorMessage>) {
    for _door_message in door_messages.read() {
        // TODO: process option to enter door
        // println!("Received door message: {:?}", _door_message);
    }
}

fn system(
    rapier_context: ReadRapierContext,
    player_query: Query<Entity, With<Player>>,
    door_query: Query<(Entity, &Door)>,
    mut door_messages: MessageWriter<DoorMessage>,
    mut doors_in_range: Local<HashSet<usize>>,
) {
    let Ok(rapier_context) = rapier_context.single() else {
        return;
    };

    let mut doors_in_range_this_frame = HashSet::<usize>::new();

    for player_entity in &player_query {
        for (door_entity, door) in &door_query {
            if rapier_context.intersection_pair(player_entity, door_entity) == Some(true) {
                doors_in_range_this_frame.insert(door.0);
            }
        }
    }

    // doors that weren't in range last frame
    for &door_id in doors_in_range_this_frame.difference(&doors_in_range) {
        door_messages.write(DoorMessage::EnteredDoorRange(door_id));
    }
    // doors that were in range last frame
    for &door_id in doors_in_range.difference(&doors_in_range_this_frame) {
        door_messages.write(DoorMessage::LeftDoorRange(door_id));
    }

    *doors_in_range = doors_in_range_this_frame;
}
