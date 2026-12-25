import {
  requestRecordingPermissionsAsync,
  setAudioModeAsync,
  useAudioPlayer,
  useAudioRecorder,
} from 'expo-audio';
import { getDocumentAsync } from 'expo-document-picker';
import { impactAsync, ImpactFeedbackStyle } from 'expo-haptics';
import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';

import { ble } from './src/proof/ble';
import type { Found } from './src/proof/ble.types';
import { describeFile } from './src/proof/describeFile';
import { useLog } from './src/proof/log';
import { Pulse } from './src/proof/Pulse';
import { QrView } from './src/proof/QrView';
import { SPEECH_AAC } from './src/proof/recording';

export default function App() {
  const { lines, add } = useLog();
  const [devices, setDevices] = useState<Found[]>([]);
  const [camera, setCamera] = useState(false);
  const recorder = useAudioRecorder(SPEECH_AAC);
  const player = useAudioPlayer(null);

  const run = (task: () => Promise<string>) => () => {
    impactAsync(ImpactFeedbackStyle.Light).catch(() => {});
    task().then(add, (error: unknown) => add(String(error)));
  };

  const scan = run(() => {
    setDevices([]);
    return ble.scan((d) => setDevices((all) => [...all.filter((x) => x.id !== d.id), d]));
  });

  const record = run(async () => {
    const { granted } = await requestRecordingPermissionsAsync();
    if (!granted) return 'microphone refused';
    await setAudioModeAsync({ allowsRecording: true, playsInSilentMode: true });
    await recorder.prepareToRecordAsync();
    recorder.record();
    await new Promise((done) => setTimeout(done, 2000));
    await recorder.stop();
    await setAudioModeAsync({ allowsRecording: false, playsInSilentMode: true });
    const { uri } = recorder;
    if (!uri) return 'nothing recorded';
    player.replace(uri);
    player.play();
    return `recorded ${await describeFile(uri)}`;
  });

  const pick = run(async () => {
    const result = await getDocumentAsync({ type: 'audio/*' });
    const file = result.assets?.[0];
    return file ? `${file.name}: ${await describeFile(file.uri)}` : 'nothing picked';
  });

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.screen}>
        <ScrollView contentContainerStyle={styles.content}>
          <Text style={styles.title}>Zan Bot library check</Text>
          <Pulse />
          <Button label="Scan for robot" onPress={scan} />
          {devices.map((d) => (
            <Button
              key={d.id}
              label={`Connect to ${d.name}`}
              onPress={run(() => ble.prepare(d.id, (bytes) => add(`event, ${bytes.length} bytes`)))}
            />
          ))}
          <Button label={camera ? 'Close camera' : 'Scan a QR code'} onPress={() => setCamera(!camera)} />
          {camera && (
            <QrView
              onCode={(data) => {
                setCamera(false);
                add(`QR: ${data}`);
              }}
            />
          )}
          <Button label="Record 2 seconds" onPress={record} />
          <Button label="Pick a sound file" onPress={pick} />
          {lines.map((line, i) => (
            <Text key={i}>{line}</Text>
          ))}
        </ScrollView>
      </SafeAreaView>
      <StatusBar style="dark" />
    </SafeAreaProvider>
  );
}

function Button({ label, onPress }: { label: string; onPress: () => void }) {
  return (
    <Pressable style={styles.button} onPress={onPress} accessibilityRole="button">
      <Text style={styles.buttonText}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: '#fff' },
  content: { alignItems: 'center', gap: 12, padding: 16 },
  title: { fontSize: 20, fontWeight: '700' },
  button: { backgroundColor: '#1f6feb', borderRadius: 10, paddingHorizontal: 20, paddingVertical: 12 },
  buttonText: { color: '#fff', fontSize: 16 },
});
