import { describe, expect, it, vi } from "vitest";

import { analyzeImage, buildBackendAssetUrl, fetchRecords } from "./imageAnalysis";

describe("影像分析接口", () => {
  it("以表单方式上传图片并返回分析结果", async () => {
    const payload = {
      success: true,
      message: "分析完成",
      data: {
        record_id: 1001,
        patient_id: 1,
        result: "疑似肺炎",
        confidence: 0.87,
        image_url: "/uploads/1001.png",
        heatmap_url: "/outputs/1001_gradcam.png",
        report: "AI 辅助分析结果：疑似肺炎。",
        model_name: "ResNet18 真实模型",
        analysis_mode: "real",
      },
    };
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => payload,
    });

    const file = new File(["image"], "chest.png", { type: "image/png" });
    const result = await analyzeImage({
      patient: {
        patientId: 1,
        patientNo: "P001",
        name: "李明",
        gender: "男",
        age: 51,
        clinicalInfo: "咳嗽、发热3天",
      },
      file,
    });

    expect(global.fetch).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/images/analyze",
      expect.objectContaining({
        method: "POST",
        body: expect.any(FormData),
      }),
    );
    const formData = global.fetch.mock.calls[0][1].body;
    expect(formData.get("patient_id")).toBe("1");
    expect(formData.get("patient_no")).toBe("P001");
    expect(formData.get("patient_name")).toBe("李明");
    expect(formData.get("gender")).toBe("男");
    expect(formData.get("age")).toBe("51");
    expect(formData.get("clinical_info")).toBe("咳嗽、发热3天");
    expect(result).toEqual(payload.data);
  });

  it("拉取历史记录列表", async () => {
    const payload = {
      success: true,
      message: "查询成功",
      data: [
        {
          record_id: 1001,
          patient_name: "李明",
          result: "疑似肺炎",
          confidence: 0.87,
          created_at: "2026-05-15 10:30:00",
        },
      ],
    };
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => payload,
    });

    const records = await fetchRecords({ patientName: "李" });

    expect(global.fetch).toHaveBeenCalledWith(
      "http://127.0.0.1:8000/api/records?patient_name=%E6%9D%8E",
    );
    expect(records).toEqual(payload.data);
  });

  it("把后端返回的相对资源路径转成完整访问地址", () => {
    expect(buildBackendAssetUrl("/outputs/1001_gradcam.png")).toBe(
      "http://127.0.0.1:8000/outputs/1001_gradcam.png",
    );
  });
});
