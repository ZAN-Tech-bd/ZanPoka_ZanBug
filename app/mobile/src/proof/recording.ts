import { type RecordingOptions, RecordingPresets } from 'expo-audio';

// Contract section 7: mono AAC in ADTS form, 64 kbps for speech.
export const SPEECH_AAC: RecordingOptions = {
  extension: '.aac',
  sampleRate: 44100,
  numberOfChannels: 1,
  bitRate: 64000,
  android: { outputFormat: 'aac_adts', audioEncoder: 'aac' },
  ios: RecordingPresets.HIGH_QUALITY.ios,
  // Browsers cannot record ADTS; the web preview only needs something playable.
  web: { mimeType: 'audio/webm', bitsPerSecond: 64000 },
};
