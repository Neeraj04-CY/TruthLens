export async function analyzeText(text) {
    const response = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ text }),
    });
    if (!response.ok) {
        throw new Error(`API request failed: ${response.status}`);
    }
    return (await response.json());
}
export async function getDemoScenarios() {
    const response = await fetch("http://localhost:8000/demo-scenarios");
    if (!response.ok) {
        throw new Error(`Demo scenarios request failed: ${response.status}`);
    }
    return (await response.json());
}
export async function analyzeFiles(files) {
    const formData = new FormData();
    files.forEach((file) => formData.append("files", file));
    const response = await fetch("http://localhost:8000/analyze-files", {
        method: "POST",
        body: formData,
    });
    if (!response.ok) {
        throw new Error(`File analysis request failed: ${response.status}`);
    }
    return (await response.json());
}
