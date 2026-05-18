import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";

const currentDir = dirname(fileURLToPath(import.meta.url));

describe("影像预览热力图展示", () => {
  it("使用后端返回的 Grad-CAM 图片，而不是固定位置的 CSS 假热力图", () => {
    const appVue = readFileSync(resolve(currentDir, "App.vue"), "utf8");

    expect(appVue).toContain(':src="heatmapPreviewUrl"');
    expect(appVue).not.toContain('class="heatmap-overlay"></div>');
  });

  it("按分析结果区分 Grad-CAM 说明，避免正常结果被解释成异常区域", () => {
    const appVue = readFileSync(resolve(currentDir, "App.vue"), "utf8");

    expect(appVue).toContain("gradcamDescription");
    expect(appVue).toContain("模型决策关注区域");
    expect(appVue).toContain("疑似异常关注区域");
    expect(appVue).not.toContain("红色区域表示模型关注度较高的异常区域");
  });

  it("大屏下保持 X 光预览完整显示，不按宽屏比例裁切影像", () => {
    const styles = readFileSync(resolve(currentDir, "styles.css"), "utf8");

    expect(styles).toContain("height: clamp(620px, 36vw, 760px);");
    expect(styles).toContain(".xray-stage img");
    expect(styles).toContain("width: 100%;");
    expect(styles).toContain("height: 100%;");
    expect(styles).toContain("object-fit: contain;");
  });

  it("大屏布局缩短影像预览列，并给 AI 辅助分析结果留出更宽空间", () => {
    const styles = readFileSync(resolve(currentDir, "styles.css"), "utf8");

    expect(styles).toContain("grid-template-columns: minmax(350px, 370px) minmax(360px, 1.3fr) minmax(410px, 0.85fr);");
    expect(styles).not.toContain("grid-template-columns: 280px minmax(380px, 1fr) 360px;");
  });

  it("左右侧卡片拉伸到与影像预览底部平齐", () => {
    const styles = readFileSync(resolve(currentDir, "styles.css"), "utf8");

    expect(styles).toContain("grid-template-rows: auto minmax(0, 1fr);");
    expect(styles).toContain("align-content: stretch;");
    expect(styles).toContain(".upload-card,");
    expect(styles).toContain(".report-card {");
    expect(styles).toContain("flex: 1;");
    expect(styles).toContain("grid-template-rows: repeat(4, 1fr);");
  });
});
