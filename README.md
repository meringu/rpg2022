# RPG2022

![Clippy](https://github.com/meringu/rpg2022/actions/workflows/clippy_check.yml/badge.svg)

Check it out at https://rpg.henare.dev

## Development

### Prerequisites

- Rust - https://rustup.rs/
- Trunk - https://trunkrs.dev/ (only needed for web)

### Running

Native hot reload:
```
cargo watch -x run --features bevy/dynamic_linking
```

Web hot reload:
```
trunk serve
```
