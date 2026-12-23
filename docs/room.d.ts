// Artifact capability "room" (summary of the platform documentation, runtime contract 0.2.111)
// const room = await window.claude?.use?.("room")  -> namespace, or null (not available; null can take 60+ s -> show the menu meanwhile, never block)
// const user = await claude.use("user")            -> may be null; user.profiles([ids]) -> names. Prefer a nickname the player types.
interface Peer { peer: string /* stable per open document */; by: string|null; isMe: boolean; sameTab: boolean; kind: 'viewer'|'agent'; presence: Readonly<Record<string, unknown>>; updatedAt: number }
interface Room {
  // emit: admin only unless topic is opened ("interact" = Contributors and above, NOT viewers). Lossy, max 4 KiB, ~40/s shared budget (burst 80), dropped while disconnected.
  emit(topic: string /* ^[a-z][a-z0-9_.-]{0,47}$ */, data?: unknown): Promise<void>;
  on(topic: string, fn: (m: Peer & {topic: string; data?: unknown}) => void, onError?: (e:{code:string}) => void): () => void;
  // presence: ANYONE here may set it, viewers too. Per field latest value wins, null removes. Coalesced, sent whole ~30/s, whole object <= 4 KiB UTF-8 JSON, nesting <= 8. Handed to newcomers, re-sent on reconnect, cleared on leave.
  // => the robust carrier for our lockstep inputs (put a sliding window of the last command frames plus acks in presence). Intermediate values can be skipped, so always send absolute state.
  presence(patch: Record<string, unknown>): Promise<void>;
  peers(): readonly Peer[];
  onPeers(fn: (c: {peers: readonly Peer[]; joined: readonly Peer[]; left: readonly Peer[]; updated: readonly Peer[]}) => void, onError?): () => void; // at most once per animation frame (so nothing in a hidden tab!)
  connected(): boolean; onConnection(fn: (c: boolean) => void): () => void;
}
interface RoomNamespace extends Room { join(name: string /* ^[a-z0-9][a-z0-9_.-]{0,47}$ */): Promise<Room & {name: string; leave(): Promise<void>}> } // named rooms = game rooms; lobby = the namespace itself. Names are not secret. Max 16 per page. Rejects: limit_reached, not_permitted, upstream_error
// Everything heard from others is untrusted: validate, never innerHTML. Error codes reject promises, never throw synchronously.
