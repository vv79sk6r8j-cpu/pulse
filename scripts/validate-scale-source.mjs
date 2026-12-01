// Permit text-only changes to the existing implementation until a full code sandbox is available.
import ts from "typescript";
import fs from "node:fs";
import assert from "node:assert/strict";
const [original, candidate] = process.argv.slice(2);
function structure(path) {
  const source = ts.createSourceFile("source.tsx", fs.readFileSync(path, "utf8"), ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  assert.equal(source.parseDiagnostics.length, 0, "Invalid source");
  function visit(node) {
    // Preserve module paths, property names and all executable syntax.
    const parent = node.parent;
    const editable = ts.isStringLiteral(node) && parent &&
      (ts.isJsxAttribute(parent) && parent.name.getText(source) === "aria-label");
    const jsx = ts.isJsxText(node);
    // Only the fallback display string may change, never the revision key.
    const fallback = ts.isStringLiteral(node) && parent && ts.isCallExpression(parent) &&
      ts.isIdentifier(parent.expression) && parent.expression.text === "revisionText" &&
      parent.arguments.length === 2 && parent.arguments[1] === node;
    const children = node.getChildren(source);
    return [node.kind, editable || jsx || fallback ? "<text>" : children.length ? children.map(visit) : node.getText(source)];
  }
  return visit(source);
}
assert.deepEqual(structure(candidate), structure(original), "Only display text, revision fallback text and accessibility labels may change in this build mode");
