// Ambient declarations for the library's plain-JS modules and JSON
// data imported by the storytelling components (type-only; no code).
declare module '*.mjs' {
  const value: any;
  export = value;
}
declare module '*.json' {
  const value: any;
  export default value;
}
