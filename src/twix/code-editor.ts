import { basicSetup, EditorView } from "codemirror";
import { javascript } from "@codemirror/lang-javascript";

export function mountCodeEditor(textarea: HTMLTextAreaElement) {
  const host = document.createElement("div");
  textarea.insertAdjacentElement("afterend", host);
  const view = new EditorView({
    doc: textarea.value,
    parent: host,
    extensions: [
      basicSetup,
      javascript({ typescript: true, jsx: true }),
      EditorView.lineWrapping,
      EditorView.editable.of(!textarea.readOnly && !textarea.disabled),
      EditorView.contentAttributes.of({ "aria-label": textarea.getAttribute("aria-label") || "Исходный код калькулятора" }),
      EditorView.updateListener.of(update => {
        if (update.docChanged) textarea.value = update.state.doc.toString();
      }),
    ],
  });
  textarea.hidden = true;
  return view;
}
