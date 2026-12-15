from pathlib import Path
import re

path = Path("app/src/main/java/com/lifeos/app/MainActivity.kt")
text = path.read_text(encoding="utf-8")

marker = "private val ComponentActivity.lifeStore"
if marker not in text:
    raise SystemExit("MainActivity.kt structure changed: app storage marker not found")

imports = """import android.Manifest
import android.app.AlarmManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.LocalTime
import java.time.format.DateTimeFormatter

"""
body = text[text.index(marker):]
text = "package com.lifeos.app\n\n" + imports + body

# Make the save helper available before the import-result callback uses it.
save_match = re.search(r"    fun save\(list: List<Entry>\) \{.*?\n    \}\n", text, re.S)
if save_match:
    save_block = save_match.group(0)
    text = text[:save_match.start()] + text[save_match.end():]
    anchor = '    var sessions by remember { mutableIntStateOf(0) }\n'
    if anchor not in text:
        raise SystemExit("Could not locate state declaration for save helper")
    text = text.replace(anchor, anchor + save_block, 1)
elif "fun save(list: List<Entry>)" not in text:
    raise SystemExit("Could not locate save helper")

text = text.replace(
    "val weekday = arabicWeekday(LocalDate.now())",
    "val weekday = LocalDate.now().dayOfWeek.arabicName()"
)

# Display compact English weekday labels in the calendar and weekly headers.
text = text.replace(".dayOfWeek.arabicName()", ".dayOfWeek.englishShortName()")
weekday_helper = """
private fun DayOfWeek.englishShortName(): String = when (this) {
    DayOfWeek.MONDAY -> "Mon"
    DayOfWeek.TUESDAY -> "Tue"
    DayOfWeek.WEDNESDAY -> "Wed"
    DayOfWeek.THURSDAY -> "Thu"
    DayOfWeek.FRIDAY -> "Fri"
    DayOfWeek.SATURDAY -> "Sat"
    DayOfWeek.SUNDAY -> "Sun"
}
"""
if "fun DayOfWeek.englishShortName()" not in text:
    anchor = "private val ComponentActivity.lifeStore"
    text = text.replace(anchor, weekday_helper + "\\n" + anchor, 1)
text = text.replace(
    "modifier = Modifier.align(Alignment.CenterHorizontally))",
    "modifier = Modifier.fillMaxWidth(), textAlign = TextAlign.Center)"
)

if "fun WeeklyView(entries: List<Entry>)" not in text:
    anchor = "@Composable\nfun Pomodoro("
    weekly = """@Composable
fun WeeklyView(entries: List<Entry>) {
    val weekEntries = makeWeekOccurrences(entries)
    Text("جدول الأسبوع", color = Color.White, fontSize = 22.sp, fontWeight = FontWeight.Bold)
    Spacer(Modifier.height(8.dp))
    if (weekEntries.isEmpty()) {
        Text("لا توجد مواعيد مسجلة خلال الأيام السبعة القادمة.", color = MUTED)
    } else {
        LazyColumn(verticalArrangement = Arrangement.spacedBy(6.dp)) {
            items(weekEntries, key = { it.id }) { entry ->
                Surface(color = PANEL, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(12.dp)) {
                        Text(entry.title, color = Color.White, fontWeight = FontWeight.SemiBold)
                        Text("${entry.date}  •  ${entry.time}", color = MINT, fontSize = 12.sp)
                        if (entry.endTime.isNotBlank()) Text("حتى ${entry.endTime}", color = MUTED, fontSize = 11.sp)
                    }
                }
            }
        }
    }
}

"""
    if anchor not in text:
        raise SystemExit("Could not locate Pomodoro composable for weekly view")
    text = text.replace(anchor, weekly + anchor, 1)

path.write_text(text, encoding="utf-8")
print("Applied LIFE OS Kotlin compile fixes.")


# Create a native Android launcher icon (dark cinematic clock + task checklist).
from pathlib import Path
res = Path("app/src/main/res")
(res / "mipmap-anydpi").mkdir(parents=True, exist_ok=True)
(res / "mipmap-anydpi-v26").mkdir(parents=True, exist_ok=True)
(res / "drawable").mkdir(parents=True, exist_ok=True)
(res / "values").mkdir(parents=True, exist_ok=True)

(res / "values" / "lifeos_icon.xml").write_text("""<resources>
    <color name="lifeos_icon_background">#070B16</color>
</resources>
""", encoding="utf-8")

(res / "drawable" / "lifeos_icon_background.xml").write_text("""<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <corners android:radius="24dp" />
    <gradient android:angle="315" android:startColor="#111B32" android:centerColor="#080D19" android:endColor="#02040A" />
    <stroke android:width="2dp" android:color="#176BCE" />
</shape>
""", encoding="utf-8")

(res / "drawable" / "lifeos_icon_foreground.xml").write_text("""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#00000000" android:strokeColor="#159BFF" android:strokeWidth="2.5"
        android:pathData="M14,56 C14,29 33,12 57,12 C79,12 95,29 95,48" />
    <path android:fillColor="#101A2D" android:strokeColor="#B9D9FF" android:strokeWidth="2.2"
        android:pathData="M13,51 A34,34 0,1 0,81 51 A34,34 0,1 0,13 51 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#168FFF" android:strokeWidth="2"
        android:pathData="M20,51 A27,27 0,1 0,74 51 A27,27 0,1 0,20 51 Z" />
    <path android:fillColor="#EAF4FF" android:pathData="M45,25 L49,25 L49,31 L45,31 Z M65,50 L71,50 L71,54 L65,54 Z M45,71 L49,71 L49,77 L45,77 Z M24,50 L30,50 L30,54 L24,54 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#F1F7FF" android:strokeWidth="3.4" android:strokeLineCap="round"
        android:pathData="M47,51 L47,34 M47,51 L62,42" />
    <path android:fillColor="#138FFF" android:pathData="M47,47 A4,4 0,1 0,47 55 A4,4 0,1 0,47 47 Z" />
    <path android:fillColor="#111C30" android:strokeColor="#5CB8FF" android:strokeWidth="2"
        android:pathData="M58,54 L91,54 Q96,54 96,59 L96,88 Q96,93 91,93 L58,93 Q53,93 53,88 L53,59 Q53,54 58,54 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#16A0FF" android:strokeWidth="3.2" android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M61,65 L65,69 L72,61 M61,79 L65,83 L72,75" />
    <path android:fillColor="#D9E9FF" android:pathData="M76,64 L89,64 L89,67 L76,67 Z M76,78 L89,78 L89,81 L76,81 Z" />
</vector>
""", encoding="utf-8")

(res / "mipmap-anydpi" / "ic_launcher.xml").write_text("""<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#070B16" android:pathData="M0,0h108v108h-108z" />
    <path android:fillColor="#00000000" android:strokeColor="#168FFF" android:strokeWidth="3"
        android:pathData="M12,54 A34,34 0,1 0,80 54 A34,34 0,1 0,12 54 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#EAF4FF" android:strokeWidth="4" android:strokeLineCap="round"
        android:pathData="M46,54 L46,33 M46,54 L62,43" />
    <path android:fillColor="#111C30" android:strokeColor="#39A9FF" android:strokeWidth="2"
        android:pathData="M59,55h32v35h-32z" />
    <path android:fillColor="#00000000" android:strokeColor="#168FFF" android:strokeWidth="3" android:strokeLineCap="round"
        android:pathData="M64,67l4,4 7,-8 M64,81l4,4 7,-8" />
</vector>
""", encoding="utf-8")

(res / "mipmap-anydpi-v26" / "ic_launcher.xml").write_text("""<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/lifeos_icon_background" />
    <foreground android:drawable="@drawable/lifeos_icon_foreground" />
</adaptive-icon>
""", encoding="utf-8")

manifests = list(Path("app/src/main").rglob("AndroidManifest.xml"))
if not manifests:
    raise SystemExit("AndroidManifest.xml not found while installing launcher icon")
manifest = manifests[0]
manifest_text = manifest.read_text(encoding="utf-8")
import re as _re
if 'android:icon=' in manifest_text:
    manifest_text = _re.sub(r'android:icon="[^"]+"', 'android:icon="@mipmap/ic_launcher"', manifest_text, count=1)
else:
    manifest_text = manifest_text.replace("<application", '<application android:icon="@mipmap/ic_launcher"', 1)
if 'android:roundIcon=' in manifest_text:
    manifest_text = _re.sub(r'android:roundIcon="[^"]+"', 'android:roundIcon="@mipmap/ic_launcher"', manifest_text, count=1)
manifest.write_text(manifest_text, encoding="utf-8")
print("Installed LIFE OS launcher icon resources.")

from pathlib import Path
p=Path("app/src/main/java/com/lifeos/app/MainActivity.kt")
t=p.read_text(encoding="utf-8")
def imp(x):
    global t
    if x not in t: t=t.replace("import android.Manifest",x+"\nimport android.Manifest",1)
for x in ["import android.app.Activity","import android.hardware.biometrics.BiometricPrompt","import android.os.CancellationSignal","import android.widget.NumberPicker","import androidx.compose.ui.viewinterop.AndroidView"]:
    imp(x)
t=t.replace('val formatKey = stringPreferencesKey("time_format")','val formatKey = stringPreferencesKey("time_format")\n    val lockKey = stringPreferencesKey("biometric_lock")')
t=t.replace('val timeFormat by (activity?.lifeStore?.data?.map { it[formatKey] ?: "12" })?.collectAsState(initial = "12") ?: remember { mutableStateOf("12") }','''val timeFormat by (activity?.lifeStore?.data?.map { it[formatKey] ?: "12" })?.collectAsState(initial = "12") ?: remember { mutableStateOf("12") }
    val lockEnabled by (activity?.lifeStore?.data?.map { it[lockKey] == "on" })?.collectAsState(initial = false) ?: remember { mutableStateOf(false) }
    var unlocked by remember { mutableStateOf(false) }
    var authMessage by remember { mutableStateOf("") }''')
t=t.replace('var start by remember { mutableStateOf("") }\n    var end by remember { mutableStateOf("") }','var start by remember { mutableStateOf("") }\n    var end by remember { mutableStateOf("") }\n    var showStartPicker by remember { mutableStateOf(false) }\n    var showEndPicker by remember { mutableStateOf(false) }')
t=t.replace('    MaterialTheme(colorScheme = darkColorScheme(primary = MINT, secondary = GREEN, background = BG, surface = PANEL)) {','''    if (lockEnabled && !unlocked) {
        MaterialTheme(colorScheme = darkColorScheme(primary = MINT, secondary = GREEN, background = BG, surface = PANEL)) {
            Column(Modifier.fillMaxSize().background(BG).padding(24.dp), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
                Text("LIFE OS", color = MINT, fontSize = 30.sp, fontWeight = FontWeight.Black)
                Text("التطبيق محمي بالبصمة", color = Color.White, fontSize = 18.sp)
                Button(onClick = {
                    val host = activity
                    if (host != null && Build.VERSION.SDK_INT >= 28) {
                        val prompt = BiometricPrompt.Builder(host).setTitle("فتح LIFE OS")
                            .setSubtitle("استخدم بصمتك أو قفل شاشة الهاتف")
                            .setDescription("التحقق مطلوب لحماية بياناتك")
                            .setDeviceCredentialAllowed(true).build()
                        prompt.authenticate(CancellationSignal(), host.mainExecutor,
                            object : BiometricPrompt.AuthenticationCallback() {
                                override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult?) { unlocked = true; authMessage = "" }
                                override fun onAuthenticationError(errorCode: Int, errString: CharSequence?) { authMessage = errString?.toString() ?: "تعذر التحقق" }
                                override fun onAuthenticationFailed() { authMessage = "لم يتم التعرف على البصمة" }
                            })
                    } else authMessage = "البصمة غير مدعومة على هذا الإصدار"
                }, colors = ButtonDefaults.buttonColors(containerColor = GREEN)) { Text("فتح بالبصمة") }
                if (authMessage.isNotBlank()) Text(authMessage, color = MUTED)
            }
        }
    } else MaterialTheme(colorScheme = darkColorScheme(primary = MINT, secondary = GREEN, background = BG, surface = PANEL)) {''')
t=t.replace('''{ if (Build.VERSION.SDK_INT >= 33) notificationPermissionLauncher.launch(android.Manifest.permission.POST_NOTIFICATIONS) })''','''{ if (Build.VERSION.SDK_INT >= 33) notificationPermissionLauncher.launch(android.Manifest.permission.POST_NOTIFICATIONS) },
                    lockEnabled, { v -> scope.launch { activity?.lifeStore?.edit { it[lockKey] = if (v) "on" else "off" } }; unlocked = !v })''')
t=t.replace('''OutlinedTextField(start, { start = it }, label = { Text("من (08:30 AM)") }, modifier = Modifier.weight(1f), singleLine = true)
                                OutlinedTextField(end, { end = it }, label = { Text("إلى") }, modifier = Modifier.weight(1f), singleLine = true)''','''OutlinedButton(onClick = { showStartPicker = true }, modifier = Modifier.weight(1f)) { Text("من: " + displayTime(start)) }
                                OutlinedButton(onClick = { showEndPicker = true }, modifier = Modifier.weight(1f)) { Text("إلى: " + displayTime(end)) }''')
t=t.replace('''    MaterialTheme(colorScheme = darkColorScheme(primary = MINT, secondary = GREEN, background = BG, surface = PANEL)) {''','''    if (showStartPicker) WheelTimePickerDialog("وقت البداية", start, { start = it }, { showStartPicker = false })
    if (showEndPicker) WheelTimePickerDialog("وقت النهاية", end, { end = it }, { showEndPicker = false })
    MaterialTheme(colorScheme = darkColorScheme(primary = MINT, secondary = GREEN, background = BG, surface = PANEL)) {''',1) if False else t
# Insert dialogs at function scope immediately before biometric gate
t=t.replace('''    if (lockEnabled && !unlocked) {''','''    if (showStartPicker) WheelTimePickerDialog("وقت البداية", start, { start = it }, { showStartPicker = false })
    if (showEndPicker) WheelTimePickerDialog("وقت النهاية", end, { end = it }, { showEndPicker = false })
    if (lockEnabled && !unlocked) {''',1)
t=t.replace('''fun Settings(format: String, setFormat: (String) -> Unit, entries: List<Entry>,
             export: () -> Unit, import: () -> Unit, notifications: () -> Unit) {''','''fun Settings(format: String, setFormat: (String) -> Unit, entries: List<Entry>,
             export: () -> Unit, import: () -> Unit, notifications: () -> Unit,
             lockEnabled: Boolean, setLock: (Boolean) -> Unit) {''')
t=t.replace('''    Spacer(Modifier.height(10.dp))
    Button(onClick = notifications''','''    Spacer(Modifier.height(10.dp))
    Text("الخصوصية والأمان", color = MINT, fontWeight = FontWeight.Bold)
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text("قفل التطبيق بالبصمة", color = Color.White)
            Text("يتطلب بصمة أو قفل شاشة الهاتف عند فتح التطبيق", color = MUTED, fontSize = 10.sp)
        }
        Switch(checked = lockEnabled, onCheckedChange = setLock)
    }
    Spacer(Modifier.height(10.dp))
    Button(onClick = notifications''')
anchor='@Composable\nfun Home(entries: List<Entry>, navigate: (String) -> Unit) {'
wheel=r'''
private fun displayTime(value: String): String {
    val parsed = runCatching { LocalTime.parse(value) }.getOrNull() ?: return if (value.isBlank()) "اختيار الوقت" else value
    return parsed.format(DateTimeFormatter.ofPattern("hh:mm a", java.util.Locale.US))
}
@Composable
fun WheelTimePickerDialog(title: String, initial: String, onConfirm: (String) -> Unit, onDismiss: () -> Unit) {
    val init = runCatching { LocalTime.parse(initial) }.getOrNull() ?: LocalTime.of(8,0)
    var hour by remember { mutableIntStateOf((init.hour % 12).let { if (it == 0) 12 else it }) }
    var minute by remember { mutableIntStateOf(init.minute) }
    var period by remember { mutableIntStateOf(if (init.hour >= 12) 1 else 0) }
    AlertDialog(onDismissRequest=onDismiss, title={ Text(title, color=Color.White) },
        text={ Row(Modifier.fillMaxWidth(), horizontalArrangement=Arrangement.Center, verticalAlignment=Alignment.CenterVertically) {
            AndroidView(factory={ c -> NumberPicker(c).apply { minValue=1; maxValue=12; value=hour; wrapSelectorWheel=true; setOnValueChangedListener { _,_,v -> hour=v } } },
                update={ it.value=hour }, modifier=Modifier.width(76.dp).height(150.dp))
            Text(":", color=Color.White, fontSize=25.sp)
            AndroidView(factory={ c -> NumberPicker(c).apply { minValue=0; maxValue=59; value=minute; setFormatter { "%02d".format(it) }; wrapSelectorWheel=true; setOnValueChangedListener { _,_,v -> minute=v } } },
                update={ it.value=minute }, modifier=Modifier.width(76.dp).height(150.dp))
            AndroidView(factory={ c -> NumberPicker(c).apply { minValue=0; maxValue=1; displayedValues=arrayOf("AM","PM"); value=period; setOnValueChangedListener { _,_,v -> period=v } } },
                update={ it.value=period }, modifier=Modifier.width(76.dp).height(150.dp))
        } },
        confirmButton={ TextButton(onClick={ val h=(hour%12)+if(period==1) 12 else 0; onConfirm("%02d:%02d".format(h,minute)); onDismiss() }) { Text("تأكيد",color=MINT) } },
        dismissButton={ TextButton(onClick=onDismiss) { Text("إلغاء",color=MUTED) } }, containerColor=PANEL)
}
'''
if anchor in t and "fun WheelTimePickerDialog(" not in t: t=t.replace(anchor,wheel+anchor,1)
p.write_text(t,encoding="utf-8")
print("Added biometric lock and AM/PM numeric wheel picker.")

# Harden biometric gating: do not render private app content until DataStore has loaded,
# and require a fresh unlock after the activity leaves the foreground.
required_lock_line = 'val lockEnabled by (activity?.lifeStore?.data?.map { it[lockKey] == "on" })?.collectAsState(initial = false) ?: remember { mutableStateOf(false) }'
if required_lock_line not in t:
    raise SystemExit("Biometric lock preference declaration not found; refusing unsafe partial patch")
t = t.replace(required_lock_line, '''val lockPreference by (activity?.lifeStore?.data?.map { it[lockKey] ?: "off" })?.collectAsState(initial = "loading") ?: remember { mutableStateOf("loading") }
    val lockEnabled = lockPreference == "on"''', 1)
if "import androidx.lifecycle.Lifecycle" not in t:
    t = t.replace("import androidx.activity.ComponentActivity", "import androidx.activity.ComponentActivity\nimport androidx.lifecycle.Lifecycle\nimport androidx.lifecycle.LifecycleEventObserver", 1)
observer_anchor = 'var authMessage by remember { mutableStateOf("") }'
if observer_anchor not in t:
    raise SystemExit("Biometric state anchor not found; refusing to skip foreground lock")
t = t.replace(observer_anchor, observer_anchor + '''
    DisposableEffect(activity, lockEnabled) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_STOP && lockEnabled) unlocked = false
        }
        activity?.lifecycle?.addObserver(observer)
        onDispose { activity?.lifecycle?.removeObserver(observer) }
    }''', 1)
gate_anchor = '    if (lockEnabled && !unlocked) {'
if gate_anchor not in t:
    raise SystemExit("Biometric screen gate not found")
t = t.replace(gate_anchor, '''    if (lockPreference == "loading") {
        MaterialTheme(colorScheme = darkColorScheme(primary = MINT, secondary = GREEN, background = BG, surface = PANEL)) {
            Box(Modifier.fillMaxSize().background(BG), contentAlignment = Alignment.Center) {
                Text("LIFE OS", color = MINT, fontSize = 28.sp, fontWeight = FontWeight.Black)
            }
        }
    } else if (lockEnabled && !unlocked) {''', 1)
if "Lifecycle.Event.ON_STOP" not in t or 'lockPreference == "loading"' not in t:
    raise SystemExit("Biometric hardening verification failed")
path.write_text(t, encoding="utf-8")
print("Hardened biometric startup gate and foreground relock.")

