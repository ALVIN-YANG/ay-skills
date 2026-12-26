# Apple streaming voice reference

Use this reference after the main workflow identifies an Apple TTS playback or audio-graph problem.

## Boundary matrix

| Evidence | Likely boundary | Next check |
|---|---|---|
| Saved provider audio is already noisy | Provider request, voice, model, or service | Compare a fixed phrase, another voice, and provider metadata |
| Saved provider audio is clean; captured mixer is noisy | Parser, decoder, converter, buffer scheduling | Compare packet/sample boundaries and decode the same bytes independently |
| Provider and mixer are clean; app output is noisy | Output graph, route, lifecycle, competing engines | Play the artifact with a system player; stop capture/output engines one at a time |
| First turn works; later turn fails | Cancellation, stale callback, queue disposal, request ownership | Add turn IDs and log open/start/finish/stop for each owner |
| Noise appears at network chunk boundaries | Chunk-as-buffer scheduling or wrong framing | Coalesce chunks; confirm chunks are not independent files |

## Known-good PCM path

Use the negotiated stream format. A previously tested MiniMax WebSocket path used signed 16-bit little-endian PCM with `format: "pcm"`, `sample_rate: 32000` and `channel: 1`. Check the actual stream before reusing this example.

For 32 kHz mono PCM, use this contract:

```swift
AudioStreamBasicDescription(
    mSampleRate: 32_000,
    mFormatID: kAudioFormatLinearPCM,
    mFormatFlags: kLinearPCMFormatFlagIsSignedInteger | kLinearPCMFormatFlagIsPacked,
    mBytesPerPacket: 2,
    mFramesPerPacket: 1,
    mBytesPerFrame: 2,
    mChannelsPerFrame: 1,
    mBitsPerChannel: 16,
    mReserved: 0
)
```

Validate the decoded stream.

- Transport boundaries can split a sample or frame. Carry incomplete bytes into the next fragment. Commit only whole frames and flag any trailing bytes at the end of the stream.
- Expected duration is `bytes / (sampleRate × channels × bytesPerSample)`.
- Raw PCM has no WAV header. Do not prepend a header per chunk.
- Hex responses contain ASCII transport data; convert hex pairs to bytes once before playback.

## AudioQueue lifecycle

Allocate several reusable buffers once per utterance. Accumulate network fragments into a FIFO, fill whole buffers, and enqueue them. Choose startup buffering from observed arrival jitter, underruns and the latency budget. Flush a short final buffer of complete frames even when the stream ends below the startup threshold. Reuse buffers returned by the output callback. Keep per-fragment allocations out of the callback.

Track `inputFinished`, `buffersInFlight`, available buffers, pending bytes, started state, turn ID, and one completion continuation. Finish only when input is closed, pending bytes are empty, and all queued buffers have returned. Stop, dispose, and resume continuations exactly once.

Apple documents Audio Queue Services as the hardware and buffer manager, and its output callback as the point where a consumed buffer becomes reusable:

- [Audio Queue Services](https://developer.apple.com/documentation/audiotoolbox/audio-queue-services)
- [AudioQueueNewOutput](https://developer.apple.com/documentation/audiotoolbox/audioqueuenewoutput%28_%3A_%3A_%3A_%3A_%3A_%3A_%3A%29)
- [AudioQueueOutputCallback](https://developer.apple.com/documentation/audiotoolbox/audioqueueoutputcallback)

## Compressed fallback

If PCM is unavailable, use Audio File Stream Services or another proven incremental system parser and preserve packet descriptions, decoder state, and magic cookies when required. Do not concatenate independent MP3 files and assume they form one stream. Do not make a handwritten frame sanitizer the default repair; first prove malformed frames exist and that decoder-state continuity is preserved.

Current provider behavior should be checked against its official endpoint documentation, such as [MiniMax T2A WebSocket](https://platform.minimax.io/docs/api-reference/speech-t2a-websocket).

## Audio graph ownership

An inactive microphone handler does not mean its `AVAudioEngine` stopped owning the device. For half-duplex coaching, stop or suspend capture before TTS playback and restart it after playback completion. Do not keep multiple output engines alive for convenience.

Full-duplex barge-in is a separate product and architecture choice. It needs echo cancellation, route handling, interruption policy, and explicit mixing; do not accidentally create it by leaving capture and playback graphs running together.

## Match verification to the claim

- For source or decoder checks, validate format, byte alignment, duration and errors on a non-sensitive fixture. Compare the provider and mixer artifacts from the same turn numerically or by independent playback.
- For turn ownership, exercise consecutive turns, replay, stop during speech and ASR resume. Check that each successful turn opens, starts and finishes once, with no underrun or stale completion.
- For a real-device claim, test the installed target build on the affected speaker or headset when authorized. Human listening establishes whether crackle, clipping, timing or voice quality improved.

Remove temporary audio captures and diagnostic taps after diagnosis. Preserve them in a recoverable private location only when further comparison is required.
