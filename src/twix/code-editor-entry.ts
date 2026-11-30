import { mountCodeEditor } from "./code-editor";
document.querySelectorAll<HTMLTextAreaElement>("textarea[data-pulse-code-editor]").forEach(mountCodeEditor);
