import { CameraView, useCameraPermissions } from 'expo-camera';
import { useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';

export function QrView({ onCode }: { onCode: (data: string) => void }) {
  const [permission, requestPermission] = useCameraPermissions();

  useEffect(() => {
    if (permission && !permission.granted && permission.canAskAgain) void requestPermission();
  }, [permission, requestPermission]);

  if (!permission?.granted) return <Text>Waiting for camera permission</Text>;

  return (
    <View style={styles.frame}>
      <CameraView
        style={StyleSheet.absoluteFill}
        barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
        onBarcodeScanned={({ data }) => onCode(data)}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  frame: { width: '100%', height: 240, overflow: 'hidden', borderRadius: 12 },
});
