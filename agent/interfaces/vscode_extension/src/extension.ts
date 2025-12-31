import * as vscode from 'vscode';
import { AgentPanel } from './panels/AgentPanel';
import { spawn, ChildProcess } from 'child_process';
import * as path from 'path';

let agentProcess: ChildProcess | null = null;

export function activate(context: vscode.ExtensionContext) {
    console.log('Local AI Agent extension activated');

    // Start agent server
    startAgentServer(context);

    // Register commands
    context.subscriptions.push(
        vscode.commands.registerCommand('localAgent.openPanel', () => {
            AgentPanel.render(context.extensionUri);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('localAgent.askQuestion', async () => {
            const question = await vscode.window.showInputBox({
                prompt: 'Ask the agent a question',
                placeHolder: 'e.g., How do I implement authentication?'
            });

            if (question) {
                AgentPanel.render(context.extensionUri);
                AgentPanel.currentPanel?.sendMessage(question);
            }
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('localAgent.explainCode', async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) {
                return;
            }

            const selection = editor.document.getText(editor.selection);
            if (!selection) {
                vscode.window.showWarningMessage('Please select some code first');
                return;
            }

            const fileName = path.basename(editor.document.fileName);
            const question = `Explain this code from ${fileName}:\n\n\`\`\`\n${selection}\n\`\`\``;

            AgentPanel.render(context.extensionUri);
            AgentPanel.currentPanel?.sendMessage(question);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('localAgent.refactorCode', async () => {
            const editor = vscode.window.activeTextEditor;
            if (!editor) {
                return;
            }

            const selection = editor.document.getText(editor.selection);
            if (!selection) {
                vscode.window.showWarningMessage('Please select some code first');
                return;
            }

            const fileName = path.basename(editor.document.fileName);
            const question = `Refactor this code from ${fileName}:\n\n\`\`\`\n${selection}\n\`\`\``;

            AgentPanel.render(context.extensionUri);
            AgentPanel.currentPanel?.sendMessage(question);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('localAgent.indexWorkspace', async () => {
            const workspaceFolders = vscode.workspace.workspaceFolders;
            if (!workspaceFolders) {
                vscode.window.showWarningMessage('No workspace folder open');
                return;
            }

            vscode.window.showInformationMessage('Indexing workspace...');
            // TODO: Call agent indexing API
        })
    );
}

function startAgentServer(context: vscode.ExtensionContext) {
    // Start Python agent server for IPC
    const config = vscode.workspace.getConfiguration('localAgent');
    const port = 8765;

    // TODO: Start agent server process
    console.log('Agent server would start on port', port);
}

export function deactivate() {
    if (agentProcess) {
        agentProcess.kill();
    }
}
