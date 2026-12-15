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


print('\n===== LIFEOS_MAINACTIVITY_BEGIN =====')
print(path.read_text(encoding='utf-8'))
print('===== LIFEOS_MAINACTIVITY_END =====')
