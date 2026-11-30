import ts from 'typescript';
import fs from 'node:fs';
import assert from 'node:assert/strict';
export function validate(source) {
 const file = ts.createSourceFile('qsofa.ts', source, ts.ScriptTarget.Latest, true);
 assert.equal(file.parseDiagnostics.length,0);
 const K=ts.SyntaxKind;
 const allowed=new Set([K.SourceFile,K.EndOfFileToken,K.VariableStatement,K.ExportKeyword,K.VariableDeclarationList,K.VariableDeclaration,K.Identifier,K.ObjectLiteralExpression,K.PropertyAssignment,K.StringLiteral,K.NumericLiteral,K.TrueKeyword,K.FalseKeyword,K.AsExpression,K.TypeReference,K.FunctionDeclaration,K.Parameter,K.NumberKeyword,K.BooleanKeyword,K.Block,K.ReturnStatement,K.BinaryExpression,K.PlusToken,K.GreaterThanEqualsToken,K.LessThanEqualsToken,K.CallExpression,K.ParenthesizedExpression]);
 function visit(n){
  assert(allowed.has(n.kind),'Forbidden syntax: '+K[n.kind]);
  if(ts.isVariableDeclarationList(n)) assert(n.flags & ts.NodeFlags.Const);
  if(ts.isCallExpression(n)) assert(ts.isIdentifier(n.expression)&&n.expression.text==='Number'&&n.arguments.length===1);
  if(ts.isIdentifier(n)) {
   const p=n.parent;
   if (!(ts.isPropertyAssignment(p)&&p.name===n)) assert(['qsofaMeta','qsofaSource','calculateQsofa','respiratoryRate','systolicBP','alteredMentalStatus','Number','const'].includes(n.text),'Forbidden identifier');
  }
  if(ts.isPropertyAssignment(n)) assert(!['__proto__','constructor','prototype'].includes(n.name.text));
  ts.forEachChild(n,visit);
 }
 visit(file);
 assert.equal(file.statements.length,3);
 assert(ts.isVariableStatement(file.statements[0])&&ts.isVariableStatement(file.statements[1])&&ts.isFunctionDeclaration(file.statements[2]));
 for(const [i,name] of ['qsofaMeta','qsofaSource'].entries()){
  const d=file.statements[i].declarationList.declarations;
  assert.equal(d.length,1);assert.equal(d[0].name.text,name);
  function literal(n){assert(n);if(ts.isAsExpression(n)){assert.equal(n.type.getText(file),'const');return literal(n.expression)}if(ts.isObjectLiteralExpression(n)){for(const p of n.properties){assert(ts.isPropertyAssignment(p));literal(p.initializer)}return}assert([K.StringLiteral,K.NumericLiteral,K.TrueKeyword,K.FalseKeyword].includes(n.kind));}
  literal(d[0].initializer);
 }
 const fn=file.statements[2];assert.equal(fn.name.text,'calculateQsofa');assert.equal(fn.parameters.length,3);assert.equal(fn.body.statements.length,1);assert(ts.isReturnStatement(fn.body.statements[0]));
 for(const [i,name] of ['respiratoryRate','systolicBP','alteredMentalStatus'].entries()){const p=fn.parameters[i];assert.equal(p.name.text,name);assert(!p.initializer);}
}
const source=fs.readFileSync('src/scales/qsofa.ts','utf8');
validate(source);
for(const bad of [source+'\nprocess.exit(0)',source.replace('Number(respiratoryRate>=22)','Number(process.env)'),source.replace('return Number','while(true){}; return Number'),source.replace('category:', '__proto__:')]) assert.throws(()=>validate(bad));
