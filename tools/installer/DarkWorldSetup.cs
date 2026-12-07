using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Dark World HD-2D Setup")]
[assembly: AssemblyProduct("Dark World HD-2D Installer v1.5.0")]
[assembly: AssemblyCompany("Dark World Studio")]
[assembly: AssemblyVersion("1.5.0.0")]
[assembly: AssemblyFileVersion("1.5.0.0")]

namespace DarkWorldInstaller
{
    public class SetupForm : Form
    {
        private TextBox txtPath;
        private Button btnBrowse;
        private CheckBox chkDesktop;
        private CheckBox chkStartMenu;
        private CheckBox chkLaunch;
        private ProgressBar progressBar;
        private Label lblStatus;
        private Button btnInstall;
        private Button btnCancel;
        private bool installing = false;

        public SetupForm()
        {
            Text = "Instalador — Dark World HD-2D v1.5.0";
            Size = new Size(560, 410);
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(11, 14, 23);
            ForeColor = Color.FromArgb(245, 242, 232);
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

            var lblTitle = new Label
            {
                Text = "DARK WORLD HD-2D — v1.5.0",
                Font = new Font("Segoe UI", 16f, FontStyle.Bold),
                ForeColor = Color.FromArgb(245, 208, 97),
                Location = new Point(22, 18),
                AutoSize = true
            };
            Controls.Add(lblTitle);

            var lblSub = new Label
            {
                Text = "5 Heróis (Wallace Berserker) • Blender 5.3 HD-2D • Observador Abissal • Bestiário 3D\nInstalação limpa para Windows 64-bit (Forward+ Direct3D 12). Seu save em AppData é preservado.",
                Font = new Font("Segoe UI", 9.2f),
                ForeColor = Color.FromArgb(182, 190, 212),
                Location = new Point(24, 54),
                Size = new Size(505, 40)
            };
            Controls.Add(lblSub);

            var lblDir = new Label
            {
                Text = "Pasta de Instalação:",
                Font = new Font("Segoe UI", 9.5f, FontStyle.Bold),
                Location = new Point(24, 110),
                AutoSize = true
            };
            Controls.Add(lblDir);

            string defaultDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Programs", "Dark World HD-2D"
            );

            txtPath = new TextBox
            {
                Text = defaultDir,
                Location = new Point(24, 134),
                Size = new Size(412, 24),
                BackColor = Color.FromArgb(22, 28, 46),
                ForeColor = Color.White,
                BorderStyle = BorderStyle.FixedSingle
            };
            Controls.Add(txtPath);

            btnBrowse = new Button
            {
                Text = "Procurar...",
                Location = new Point(444, 133),
                Size = new Size(88, 26),
                FlatStyle = FlatStyle.Flat,
                BackColor = Color.FromArgb(30, 38, 62),
                ForeColor = Color.FromArgb(245, 208, 97)
            };
            btnBrowse.Click += (s, e) =>
            {
                using (var dlg = new FolderBrowserDialog { SelectedPath = txtPath.Text })
                {
                    if (dlg.ShowDialog() == DialogResult.OK && !string.IsNullOrWhiteSpace(dlg.SelectedPath))
                    {
                        txtPath.Text = dlg.SelectedPath;
                    }
                }
            };
            Controls.Add(btnBrowse);

            chkDesktop = new CheckBox
            {
                Text = "Criar atalho na Área de Trabalho (Dark World HD-2D)",
                Checked = true,
                Location = new Point(26, 178),
                AutoSize = true
            };
            Controls.Add(chkDesktop);

            chkStartMenu = new CheckBox
            {
                Text = "Criar atalho no Menu Iniciar",
                Checked = true,
                Location = new Point(26, 204),
                AutoSize = true
            };
            Controls.Add(chkStartMenu);

            chkLaunch = new CheckBox
            {
                Text = "Executar Dark World HD-2D ao concluir",
                Checked = true,
                Location = new Point(26, 230),
                AutoSize = true
            };
            Controls.Add(chkLaunch);

            progressBar = new ProgressBar
            {
                Location = new Point(24, 274),
                Size = new Size(508, 22),
                Minimum = 0,
                Maximum = 100
            };
            Controls.Add(progressBar);

            lblStatus = new Label
            {
                Text = "Pronto para instalar.",
                ForeColor = Color.FromArgb(182, 190, 212),
                Location = new Point(24, 304),
                Size = new Size(508, 22)
            };
            Controls.Add(lblStatus);

            btnInstall = new Button
            {
                Text = "Instalar Agora",
                Font = new Font("Segoe UI", 10f, FontStyle.Bold),
                Location = new Point(282, 332),
                Size = new Size(146, 32),
                FlatStyle = FlatStyle.Flat,
                BackColor = Color.FromArgb(212, 165, 52),
                ForeColor = Color.FromArgb(12, 16, 26)
            };
            btnInstall.Click += async (s, e) => await StartInstallAsync();
            Controls.Add(btnInstall);

            btnCancel = new Button
            {
                Text = "Cancelar",
                Location = new Point(436, 332),
                Size = new Size(96, 32),
                FlatStyle = FlatStyle.Flat,
                BackColor = Color.FromArgb(30, 38, 62),
                ForeColor = Color.White
            };
            btnCancel.Click += (s, e) => { if (!installing) Close(); };
            Controls.Add(btnCancel);
        }

        private async Task StartInstallAsync()
        {
            if (installing) return;
            installing = true;
            btnInstall.Enabled = false;
            btnCancel.Enabled = false;
            btnBrowse.Enabled = false;
            txtPath.Enabled = false;

            string destDir = txtPath.Text.Trim();
            bool doDesktop = chkDesktop.Checked;
            bool doStart = chkStartMenu.Checked;
            bool doLaunch = chkLaunch.Checked;

            try
            {
                await Task.Run(() => PerformInstall(destDir, doDesktop, doStart, pct =>
                {
                    BeginInvoke((Action)(() =>
                    {
                        progressBar.Value = Math.Max(0, Math.Min(100, pct));
                    }));
                }, msg =>
                {
                    BeginInvoke((Action)(() => lblStatus.Text = msg));
                }));

                lblStatus.Text = "Instalação concluída com sucesso!";
                lblStatus.ForeColor = Color.FromArgb(104, 224, 136);
                progressBar.Value = 100;

                if (doLaunch)
                {
                    string exePath = Path.Combine(destDir, "DarkWorldHD2D.exe");
                    if (File.Exists(exePath))
                    {
                        Process.Start(new ProcessStartInfo(exePath) { WorkingDirectory = destDir });
                    }
                }
                else
                {
                    MessageBox.Show("Dark World HD-2D v1.5.0 instalado em:\n" + destDir,
                        "Instalação Concluída", MessageBoxButtons.OK, MessageBoxIcon.Information);
                }
                Close();
            }
            catch (Exception ex)
            {
                MessageBox.Show("Erro durante a instalação:\n" + ex.Message,
                    "Erro", MessageBoxButtons.OK, MessageBoxIcon.Error);
                installing = false;
                btnInstall.Enabled = true;
                btnCancel.Enabled = true;
                btnBrowse.Enabled = true;
                txtPath.Enabled = true;
            }
        }

        public static void PerformInstall(string destDir, bool createDesktop, bool createStartMenu, Action<int> onProgress, Action<string> onStatus)
        {
            onStatus("Preparando diretório de destino...");
            onProgress(5);
            Directory.CreateDirectory(destDir);

            onStatus("Extraindo DarkWorldHD2D.exe e arquivos do jogo...");
            var asm = Assembly.GetExecutingAssembly();
            using (Stream resStream = asm.GetManifestResourceStream("DarkWorldPayload.zip"))
            {
                if (resStream == null)
                    throw new InvalidOperationException("Recurso embutido DarkWorldPayload.zip não encontrado.");

                using (var archive = new ZipArchive(resStream, ZipArchiveMode.Read))
                {
                    int total = Math.Max(1, archive.Entries.Count);
                    int done = 0;
                    foreach (ZipArchiveEntry entry in archive.Entries)
                    {
                        string outPath = Path.GetFullPath(Path.Combine(destDir, entry.FullName));
                        if (!outPath.StartsWith(Path.GetFullPath(destDir), StringComparison.OrdinalIgnoreCase))
                            throw new IOException("Caminho inválido no pacote.");
                        if (string.IsNullOrEmpty(entry.Name))
                        {
                            Directory.CreateDirectory(outPath);
                        }
                        else
                        {
                            Directory.CreateDirectory(Path.GetDirectoryName(outPath));
                            entry.ExtractToFile(outPath, true);
                        }
                        done++;
                        onProgress(10 + (int)(70.0 * done / total));
                    }
                }
            }

            string exePath = Path.Combine(destDir, "DarkWorldHD2D.exe");
            string uninstallBat = Path.Combine(destDir, "Uninstall.bat");
            string desktopLnk = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "Dark World HD-2D.lnk");
            string startDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.StartMenu), "Programs", "Dark World HD-2D");
            string startLnk = Path.Combine(startDir, "Dark World HD-2D.lnk");
            string startUninstLnk = Path.Combine(startDir, "Desinstalar Dark World HD-2D.lnk");

            onStatus("Gerando desinstalador e registro do Windows...");
            onProgress(85);
            File.WriteAllText(uninstallBat,
                "@echo off\r\n" +
                "echo Removendo Dark World HD-2D...\r\n" +
                "del /f /q \"" + desktopLnk + "\" 2>nul\r\n" +
                "rmdir /s /q \"" + startDir + "\" 2>nul\r\n" +
                "reg delete \"HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\DarkWorldHD2D\" /f 2>nul\r\n" +
                "start /b \"\" cmd /c \"ping 127.0.0.1 -n 2 > nul & rmdir /s /q \\\"" + destDir + "\\\"\"\r\n"
            );

            onStatus("Criando atalhos...");
            onProgress(92);
            if (createDesktop)
                CreateShortcut(desktopLnk, exePath, destDir, "Dark World HD-2D v1.5.0");
            if (createStartMenu)
            {
                Directory.CreateDirectory(startDir);
                CreateShortcut(startLnk, exePath, destDir, "Dark World HD-2D v1.5.0");
                CreateShortcut(startUninstLnk, uninstallBat, destDir, "Desinstalar Dark World HD-2D");
            }

            try
            {
                using (RegistryKey key = Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\DarkWorldHD2D"))
                {
                    if (key != null)
                    {
                        key.SetValue("DisplayName", "Dark World HD-2D");
                        key.SetValue("DisplayVersion", "1.5.0");
                        key.SetValue("Publisher", "Dark World Studio");
                        key.SetValue("InstallLocation", destDir);
                        key.SetValue("DisplayIcon", exePath);
                        key.SetValue("UninstallString", "\"" + uninstallBat + "\"");
                        key.SetValue("NoModify", 1, RegistryValueKind.DWord);
                        key.SetValue("NoRepair", 1, RegistryValueKind.DWord);
                    }
                }
            }
            catch { }

            onProgress(100);
        }

        private static void CreateShortcut(string shortcutPath, string targetPath, string workDir, string description)
        {
            Type shellType = Type.GetTypeFromProgID("WScript.Shell");
            if (shellType == null) return;
            object shell = Activator.CreateInstance(shellType);
            object lnk = shellType.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, shell, new object[] { shortcutPath });
            Type lnkType = lnk.GetType();
            lnkType.InvokeMember("TargetPath", BindingFlags.SetProperty, null, lnk, new object[] { targetPath });
            lnkType.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, lnk, new object[] { workDir });
            lnkType.InvokeMember("Description", BindingFlags.SetProperty, null, lnk, new object[] { description });
            if (targetPath.EndsWith(".exe", StringComparison.OrdinalIgnoreCase))
                lnkType.InvokeMember("IconLocation", BindingFlags.SetProperty, null, lnk, new object[] { targetPath + ",0" });
            lnkType.InvokeMember("Save", BindingFlags.InvokeMethod, null, lnk, null);
        }

        [STAThread]
        public static int Main(string[] args)
        {
            bool silent = false;
            string silentDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Programs", "Dark World HD-2D"
            );
            foreach (string a in args)
            {
                if (a.Equals("/VERYSILENT", StringComparison.OrdinalIgnoreCase) || a.Equals("/SILENT", StringComparison.OrdinalIgnoreCase))
                    silent = true;
                else if (a.StartsWith("/DIR=", StringComparison.OrdinalIgnoreCase))
                    silentDir = a.Substring(5).Trim('"');
            }

            if (silent)
            {
                PerformInstall(silentDir, false, false, _ => { }, msg => Console.WriteLine(msg));
                Console.WriteLine("SILENT_INSTALL_OK=" + silentDir);
                return 0;
            }

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupForm());
            return 0;
        }
    }
}
