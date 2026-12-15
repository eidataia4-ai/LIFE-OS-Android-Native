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
