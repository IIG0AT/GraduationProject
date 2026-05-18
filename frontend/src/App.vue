<script setup>
import { computed, onMounted, ref } from "vue";
import {
  Bell,
  Document,
  Files,
  Fold,
  FullScreen,
  Lock,
  Picture,
  Refresh,
  Search,
  Setting,
  UploadFilled,
  User,
  Warning,
  ZoomIn,
} from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";

import { analyzeImage, buildBackendAssetUrl, fetchRecords } from "./api/imageAnalysis";

const isLoggedIn = ref(false);
const loginForm = ref({
  username: "doctor",
  password: "123456",
});
const activePage = ref("analysis");
const patientForm = ref({
  patientId: 1,
  patientNo: "P20260515001",
  name: "演示患者",
  gender: "女",
  age: 42,
  clinicalInfo: "咳嗽、发热3天",
});
const patientDialogVisible = ref(false);
const patientDraft = ref({ ...patientForm.value });
const selectedFile = ref(null);
const localImageUrl = ref("");
const analysisResult = ref(null);
const isAnalyzing = ref(false);
const records = ref([]);
const recordsLoading = ref(false);
const recordSearchName = ref("");
const selectedRecord = ref(null);
const reportGenerated = ref(false);

const hasResult = computed(() => Boolean(analysisResult.value));
const currentResult = computed(() => analysisResult.value || selectedRecord.value);
const previewImageUrl = computed(() => {
  if (analysisResult.value?.image_url) {
    return buildBackendAssetUrl(analysisResult.value.image_url);
  }
  if (localImageUrl.value) {
    return localImageUrl.value;
  }
  if (selectedRecord.value?.image_url) {
    return buildBackendAssetUrl(selectedRecord.value.image_url);
  }
  return "";
});
const heatmapPreviewUrl = computed(() => {
  if (analysisResult.value?.heatmap_url) {
    return buildBackendAssetUrl(analysisResult.value.heatmap_url);
  }
  if (selectedRecord.value?.heatmap_url) {
    return buildBackendAssetUrl(selectedRecord.value.heatmap_url);
  }
  return "";
});
const confidencePercent = computed(() => {
  if (!currentResult.value) {
    return 0;
  }
  return Math.round(currentResult.value.confidence * 100);
});
const resultLevel = computed(() => {
  if (!currentResult.value) {
    return "等待分析";
  }
  return currentResult.value.result;
});
const modelDisplayName = computed(() => currentResult.value?.model_name || "等待模型分析");
const isSuspectedResult = computed(() => Boolean(currentResult.value && currentResult.value.result !== "正常"));
const gradcamDescription = computed(() => {
  if (!currentResult.value) {
    return "上传影像后显示模型决策关注区域。";
  }
  return isSuspectedResult.value
    ? "红色区域表示模型关注度较高的疑似异常关注区域。"
    : "红色区域表示模型判定为正常时关注度较高的模型决策关注区域。";
});
const reportRows = computed(() => {
  if (!currentResult.value) {
    return [
      ["影像所见", "上传影像后自动生成辅助描述。"],
      ["病灶分布", "等待 AI 分析结果。"],
      ["可能性诊断", "暂无。"],
      ["建议", "请先完成影像分析。"],
    ];
  }

  return [
    [
      "影像所见",
      isSuspectedResult.value ? "双肺纹理及局部密度改变，建议结合热力图关注区域。" : "未见明显异常高密度影。",
    ],
    [
      "病灶分布",
      isSuspectedResult.value
        ? "疑似异常关注区域见 Grad-CAM 高亮区域。"
        : "未见明确异常分布；热力图仅表示模型决策关注区域。",
    ],
    ["可能性诊断", currentResult.value.result],
    ["建议", "建议医生结合患者临床症状、体征及其他检查结果进行综合判断。"],
  ];
});

function handleFileChange(uploadFile) {
  const rawFile = uploadFile.raw;
  if (!rawFile) {
    return;
  }

  if (!rawFile.type.startsWith("image/")) {
    ElMessage.warning("请上传图片文件");
    return;
  }

  selectedFile.value = rawFile;
  analysisResult.value = null;
  reportGenerated.value = false;

  if (localImageUrl.value) {
    URL.revokeObjectURL(localImageUrl.value);
  }
  localImageUrl.value = URL.createObjectURL(rawFile);
}

async function startAnalysis() {
  if (!selectedFile.value) {
    ElMessage.warning("请先选择一张胸部 X 光图片");
    return;
  }

  isAnalyzing.value = true;
  try {
    analysisResult.value = await analyzeImage({
      patient: patientForm.value,
      file: selectedFile.value,
    });
    selectedRecord.value = analysisResult.value;
    reportGenerated.value = true;
    ElMessage.success("分析完成，记录已保存");
    await loadRecords(false);
  } catch (error) {
    ElMessage.error(error.message);
  } finally {
    isAnalyzing.value = false;
  }
}

async function loadRecords(showMessage = false) {
  recordsLoading.value = true;
  try {
    records.value = await fetchRecords({ patientName: recordSearchName.value.trim() });
    if (!selectedRecord.value && records.value.length > 0) {
      selectedRecord.value = records.value[0];
    }
    if (showMessage) {
      ElMessage.success("历史记录已更新");
    }
  } catch (error) {
    ElMessage.error(error.message);
  } finally {
    recordsLoading.value = false;
  }
}

function handleMenuSelect(index) {
  activePage.value = index;
  if (index === "records") {
    loadRecords(false);
  }
}

function handleRecordSelect(row) {
  selectedRecord.value = row;
  analysisResult.value = row;
  reportGenerated.value = true;
  activePage.value = "analysis";
}

function handleLogin() {
  if (loginForm.value.username.trim() === "doctor" && loginForm.value.password === "123456") {
    isLoggedIn.value = true;
    ElMessage.success("登录成功");
    return;
  }
  ElMessage.error("账号或密码错误，请使用演示医生账号登录");
}

function openPatientDialog() {
  patientDraft.value = { ...patientForm.value };
  patientDialogVisible.value = true;
}

function savePatientDialog() {
  patientForm.value = {
    ...patientDraft.value,
    patientId: Number(patientDraft.value.patientId) || patientForm.value.patientId,
    age: Number(patientDraft.value.age) || 0,
  };
  patientDialogVisible.value = false;
  ElMessage.success("患者信息已更新");
}

function generateReport() {
  if (!currentResult.value) {
    ElMessage.warning("请先完成影像分析，再生成辅助报告");
    return;
  }
  reportGenerated.value = true;
  ElMessage.success("结构化辅助报告已生成");
}

function saveCurrentRecord() {
  if (!currentResult.value) {
    ElMessage.warning("请先上传并分析影像，再保存记录");
    return;
  }
  ElMessage.success("当前分析记录已保存到历史记录");
}

onMounted(() => {
  loadRecords(false);
});
</script>

<template>
  <div v-if="!isLoggedIn" class="login-page">
    <section class="login-panel">
      <div class="login-mark">
        <el-icon><Picture /></el-icon>
      </div>
      <h1>基层医学影像AI辅助诊断系统</h1>
      <p>医生工作台登录</p>
      <el-form class="login-form" @submit.prevent>
        <el-form-item>
          <el-input v-model="loginForm.username" size="large" placeholder="账号">
            <template #prefix>
              <el-icon><User /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="loginForm.password"
            size="large"
            placeholder="密码"
            type="password"
            show-password
            @keyup.enter="handleLogin"
          >
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-button class="login-button" type="primary" size="large" @click="handleLogin">登录系统</el-button>
      </el-form>
      <div class="login-hint">演示账号：doctor / 123456</div>
    </section>
  </div>

  <div v-else class="console-shell">
    <aside class="console-sidebar">
      <div class="sidebar-logo">
        <el-icon><Fold /></el-icon>
      </div>
      <el-menu :default-active="activePage" class="console-menu" @select="handleMenuSelect">
        <el-menu-item index="analysis">
          <el-icon><Picture /></el-icon>
          <span>影像分析</span>
        </el-menu-item>
        <el-menu-item index="patients">
          <el-icon><User /></el-icon>
          <span>患者管理</span>
        </el-menu-item>
        <el-menu-item index="records">
          <el-icon><Files /></el-icon>
          <span>历史记录</span>
        </el-menu-item>
        <el-menu-item index="reports">
          <el-icon><Document /></el-icon>
          <span>报告管理</span>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <el-icon><Setting /></el-icon>
        <span>系统设置</span>
      </div>
    </aside>

    <main class="console-main">
      <header class="console-header">
        <div class="title-group">
          <h1>基层医学影像AI辅助诊断系统</h1>
        </div>
        <div class="doctor-zone">
          <el-icon><Bell /></el-icon>
          <div class="doctor-avatar">张</div>
          <div>
            <strong>张医生</strong>
            <span>呼吸内科 · 医师</span>
          </div>
        </div>
      </header>

      <section class="dashboard-grid">
        <div class="left-stack">
          <section class="clinical-card patient-card">
            <div class="card-header">
              <h2>患者信息</h2>
              <el-button size="small" plain @click="openPatientDialog">编辑</el-button>
            </div>
            <dl class="patient-list">
              <div><dt>姓名：</dt><dd>{{ patientForm.name }}</dd></div>
              <div><dt>性别：</dt><dd>{{ patientForm.gender }}</dd></div>
              <div><dt>年龄：</dt><dd>{{ patientForm.age }}岁</dd></div>
              <div><dt>患者ID：</dt><dd>{{ patientForm.patientId }}</dd></div>
              <div><dt>检查号：</dt><dd>{{ patientForm.patientNo }}</dd></div>
              <div><dt>临床信息：</dt><dd>{{ patientForm.clinicalInfo }}</dd></div>
            </dl>
          </section>

          <section class="clinical-card upload-card">
            <h2>上传胸部X光</h2>
            <el-upload
              class="console-upload"
              drag
              :auto-upload="false"
              accept="image/*"
              :show-file-list="false"
              :on-change="handleFileChange"
            >
              <el-icon><UploadFilled /></el-icon>
              <p>点击或拖拽文件到此处上传</p>
              <span>支持 DICOM、JPG、PNG 格式，最大10MB</span>
            </el-upload>
            <el-button
              class="primary-action"
              type="primary"
              size="large"
              :loading="isAnalyzing"
              @click="startAnalysis"
            >
              选择文件并开始分析
            </el-button>
          </section>
        </div>

        <section class="clinical-card viewer-card">
          <div class="viewer-title">
            <h2>影像预览</h2>
            <div class="viewer-tools">
              <el-icon><ZoomIn /></el-icon>
              <el-icon><Refresh /></el-icon>
              <el-icon><FullScreen /></el-icon>
            </div>
          </div>
          <div class="xray-stage">
            <img
              v-if="previewImageUrl && !(heatmapPreviewUrl && hasResult)"
              :src="previewImageUrl"
              alt="胸部 X 光影像"
            />
            <img
              v-if="heatmapPreviewUrl && hasResult"
              :src="heatmapPreviewUrl"
              alt="Grad-CAM 热力图"
              class="heatmap-image"
            />
            <el-empty v-if="!previewImageUrl" description="请上传胸部 X 光影像" />
            <div v-if="previewImageUrl" class="viewer-meta">
              <span>W: 4096 | L: 2048</span>
              <span>Image: 1/1</span>
            </div>
          </div>
        </section>

        <div class="right-stack">
          <section class="clinical-card result-card" :class="{ danger: resultLevel !== '正常' && hasResult }">
            <div class="result-head">
              <h2>AI辅助分析结果</h2>
              <el-tag v-if="hasResult" type="danger" effect="plain">置信度 {{ confidencePercent }}%</el-tag>
            </div>
            <div class="model-name">{{ modelDisplayName }}</div>
            <div class="diagnosis-name" :class="{ normal: resultLevel === '正常' }">{{ resultLevel }}</div>
            <div class="gradcam-strip">
              <strong>Grad-CAM热力图</strong>
              <span>{{ gradcamDescription }}</span>
              <div class="legend-line">
                <span>低</span>
                <div></div>
                <span>高</span>
              </div>
            </div>
          </section>

          <section class="clinical-card report-card">
            <h2>结构化辅助报告</h2>
            <div class="report-table">
              <div v-for="row in reportRows" :key="row[0]" class="report-row">
                <span>{{ row[0] }}</span>
                <p>{{ row[1] }}</p>
              </div>
            </div>
            <div class="warning-strip">
              <el-icon><Warning /></el-icon>
              <span>本结果仅供医生辅助参考，不作为最终诊断依据</span>
            </div>
            <div class="report-actions">
              <el-button plain @click="generateReport">{{ reportGenerated ? "重新生成" : "生成报告" }}</el-button>
              <el-button type="primary" @click="saveCurrentRecord">保存记录</el-button>
            </div>
          </section>
        </div>
      </section>

      <section class="clinical-card history-card">
        <div class="history-header">
          <h2>历史记录</h2>
          <div class="history-tools">
            <el-input
              v-model="recordSearchName"
              clearable
              placeholder="请输入检查号或患者姓名"
              @keyup.enter="loadRecords(true)"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button :icon="Refresh" @click="loadRecords(true)">刷新</el-button>
          </div>
        </div>
        <el-table
          v-loading="recordsLoading"
          :data="records"
          border
          height="250"
          empty-text="暂无历史记录"
          @row-click="handleRecordSelect"
        >
          <el-table-column prop="patient_no" label="检查号" min-width="150" />
          <el-table-column prop="patient_name" label="患者姓名" width="120" />
          <el-table-column prop="gender" label="性别" width="80" />
          <el-table-column prop="age" label="年龄" width="80" />
          <el-table-column prop="created_at" label="检查日期" min-width="170" />
          <el-table-column prop="result" label="AI分析结果" width="130" />
          <el-table-column label="置信度" width="110">
            <template #default="{ row }">{{ Math.round(row.confidence * 100) }}%</template>
          </el-table-column>
          <el-table-column label="报告状态" width="110">
            <template #default>已生成</template>
          </el-table-column>
          <el-table-column label="操作" width="110">
            <template #default>
              <el-button text type="primary">查看</el-button>
            </template>
          </el-table-column>
        </el-table>
      </section>
    </main>

    <el-dialog v-model="patientDialogVisible" title="编辑患者信息" width="480px">
      <el-form label-width="86px">
        <el-form-item label="患者ID">
          <el-input-number v-model="patientDraft.patientId" :min="1" controls-position="right" />
        </el-form-item>
        <el-form-item label="检查号">
          <el-input v-model="patientDraft.patientNo" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="patientDraft.name" />
        </el-form-item>
        <el-form-item label="性别">
          <el-select v-model="patientDraft.gender">
            <el-option label="男" value="男" />
            <el-option label="女" value="女" />
          </el-select>
        </el-form-item>
        <el-form-item label="年龄">
          <el-input-number v-model="patientDraft.age" :min="0" :max="120" controls-position="right" />
        </el-form-item>
        <el-form-item label="临床信息">
          <el-input v-model="patientDraft.clinicalInfo" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="patientDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="savePatientDialog">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
