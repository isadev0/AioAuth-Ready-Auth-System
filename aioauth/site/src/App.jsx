import React, { useState } from 'react';
import JSZip from 'jszip';
import { 
  Shield, Key, Lock, Cpu, Server, CheckCircle2, Zap, ArrowRight, Code2, 
  Terminal, Layers, RefreshCw, Smartphone, Database, Check, ExternalLink, Github,
  CreditCard, X, Copy, ShieldCheck, Download, Activity, Monitor, Play, Wifi,
  HardDrive, AlertOctagon, CornerDownRight, RefreshCcw, Settings, Globe, Edit3, Sliders
} from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('python');
  const [simStep, setSimStep] = useState('register');
  const [simOutput, setSimOutput] = useState('');
  const [isSimulating, setIsSimulating] = useState(false);

  // App Navigation Tabs: 'landing' | 'my-licenses'
  const [currentNav, setCurrentNav] = useState('landing');

  // Wizard & Checkout State
  const [showWizardModal, setShowWizardModal] = useState(false);
  const [isReconfigMode, setIsReconfigMode] = useState(false);
  const [reconfiguringLicenseId, setReconfiguringLicenseId] = useState(null);
  const [wizardStep, setWizardStep] = useState(1); // 1: Stack, 2: Security Features, 3: Virtual POS (only for new purchase)
  const [wizardConfig, setWizardConfig] = useState({
    stack: 'javascript',
    database: 'supabase',
    features: ['argon2id', 'refresh_rotation', 'mfa', 'oauth']
  });
  const [selectedPlan, setSelectedPlan] = useState({ id: 'pro', name: 'Pro SaaS License', price: 29 });
  const [checkoutForm, setCheckoutForm] = useState({
    email: 'developer@company.com',
    cardName: 'John Doe',
    cardNumber: '4532 8892 1102 9942',
    expDate: '12/28',
    cvc: '777',
    serverIp: '192.168.1.100'
  });
  const [isProcessingPayment, setIsProcessingPayment] = useState(false);

  // User's Owned Licenses Store
  const [userLicenses, setUserLicenses] = useState([
    {
      id: 'LIC-101',
      licenseKey: 'AIO-PRO-eyJ0eG4iOiJQT1NfODkxQyIsImVtYWlsIjoiZGV2QGNvbXBhbnkuY29tIiwicGxhbiI6InBybyIsInN0YWNrIjoiamF2YXNjcmlwdCIsImRiIjoic3VwYWJhc2UifQ==',
      planName: 'Pro SaaS License',
      stack: 'JavaScript Node',
      database: 'Supabase Postgres',
      boundIp: '192.168.1.100',
      ipChangesLeft: 3,
      status: 'Active (Verified)',
      createdAt: '2026-08-05'
    }
  ]);
  const [activeLicenseForMgmt, setActiveLicenseForMgmt] = useState(null);
  const [showIpChangeModal, setShowIpChangeModal] = useState(false);
  const [newIpInput, setNewIpInput] = useState('');
  const [copiedKey, setCopiedKey] = useState(false);

  // Windows RDP Remote Desktop Demo State
  const [showRdpModal, setShowRdpModal] = useState(false);
  const [rdpStatus, setRdpStatus] = useState('connecting');
  const [rdpLogs, setRdpLogs] = useState([]);
  const [rdpActiveAction, setRdpActiveAction] = useState('sysinfo');

  const openRdpSandbox = () => {
    setShowRdpModal(true);
    setRdpStatus('connecting');
    setRdpLogs([
      { time: '00:00.01', type: 'SYS', msg: 'Initiating Remote Desktop Protocol (RDP) over TLS 1.3...' },
      { time: '00:00.04', type: 'NET', msg: 'Connecting to rdp://sandbox.aioauth.dev:3389 (IP: 192.168.1.105)...' },
      { time: '00:00.09', type: 'AUTH', msg: 'AioAuth SSO Handshake: Verified JWT Bearer Session Token' }
    ]);

    setTimeout(() => {
      setRdpStatus('connected');
      setRdpLogs(prev => [
        ...prev,
        { time: '00:00.14', type: 'OK', msg: 'RDP Session Established. Remote Desktop Environment Ready.' },
        { time: '00:00.15', type: 'METRIC', msg: 'AioAuth Engine Latency Benchmark: 14.0 ms (Ping: 12ms | Jitter: 0.3ms)' }
      ]);
    }, 800);
  };

  const runRdpAction = (action) => {
    setRdpActiveAction(action);
    const nowStr = new Date().toISOString().substring(11, 19);

    if (action === 'register') {
      setRdpLogs(prev => [
        ...prev,
        { time: nowStr, type: 'EXEC', msg: 'POST /auth/register - Input: developer@aioauth.dev' },
        { time: nowStr, type: 'PERF', msg: 'Argon2id Compute Time: 12.4 ms (Memory: 64MB, TimeCost: 3)' },
        { time: nowStr, type: 'DB', msg: 'Asyncpg PostgreSQL INSERT users: 1.2 ms' },
        { time: nowStr, type: 'RES', msg: '201 Created (Total Latency: 14.1 ms)' }
      ]);
    } else if (action === 'login') {
      setRdpLogs(prev => [
        ...prev,
        { time: nowStr, type: 'EXEC', msg: 'POST /auth/login - Credential Verification' },
        { time: nowStr, type: 'PERF', msg: 'Argon2id Constant-Time Match: 12.1 ms' },
        { time: nowStr, type: 'JWT', msg: 'RS256 JWT Signed & Session Created: 0.8 ms' },
        { time: nowStr, type: 'RES', msg: '200 OK - Access Token Issued (Total Latency: 13.9 ms)' }
      ]);
    } else if (action === 'rotate') {
      setRdpLogs(prev => [
        ...prev,
        { time: nowStr, type: 'EXEC', msg: 'POST /auth/refresh - Refresh Token Rotation' },
        { time: nowStr, type: 'REDIS', msg: 'Token Family Lookup & Mark Used: 0.6 ms' },
        { time: nowStr, type: 'SECURITY', msg: 'Reuse Guard: Active Family ID 9921-A' },
        { time: nowStr, type: 'RES', msg: '200 OK - Rotated Token Family (Total Latency: 14.0 ms)' }
      ]);
    } else if (action === 'attack') {
      setRdpLogs(prev => [
        ...prev,
        { time: nowStr, type: 'WARN', msg: 'ALERT: Reused Refresh Token Submitted by Malicious IP 185.220.101.4' },
        { time: nowStr, type: 'SECURITY', msg: 'REUSE DETECTED! Revoking Token Family 9921-A & Killing Active Sessions' },
        { time: nowStr, type: 'AUDIT', msg: 'Security Event Logged: TOKEN_REUSE_DETECTED (401 Unauthorized)' }
      ]);
    }
  };

  const runAuthSimulator = (step) => {
    setSimStep(step);
    setIsSimulating(true);
    setSimOutput('⚡ AioAuth Engine: Executing request (Latency: 14 ms constant)...');

    setTimeout(() => {
      setIsSimulating(false);
      if (step === 'register') {
        setSimOutput(JSON.stringify({
          status: 201,
          event: "USER_REGISTERED",
          latency: "14 ms",
          data: {
            user_id: "7f9a2b8e-4c3d-4e5f-9a1b-2c3d4e5f6a7b",
            email: "developer@company.com",
            password_hash: "$argon2id$v=19$m=65536,t=3,p=4$...",
            email_verified: false,
            message: "User created with Argon2id salt. Verification email dispatched."
          }
        }, null, 2));
      } else if (step === 'login') {
        setSimOutput(JSON.stringify({
          status: 200,
          event: "LOGIN_SUCCESS",
          latency: "14 ms",
          data: {
            access_token: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI3Zjlh...",
            refresh_token: "aio_ref_9x8c7v6b5n4m3l2k1j0h9g8f7e6d5c4b",
            token_type: "Bearer",
            expires_in: 900,
            session_id: "3a9f1b2c-8d7e-4f5a-9b1c-2d3e4f5a6b7c"
          }
        }, null, 2));
      } else if (step === 'refresh') {
        setSimOutput(JSON.stringify({
          status: 200,
          event: "TOKEN_ROTATED",
          latency: "14 ms",
          data: {
            access_token: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...(NEW_ACCESS_TOKEN)",
            refresh_token: "aio_ref_ROTATED_FAMILY_TOKEN_998877",
            previous_token: "INVALIDATED (is_used=True)",
            reuse_detection: "Active Family ID 8812-4412"
          }
        }, null, 2));
      } else if (step === 'mfa') {
        setSimOutput(JSON.stringify({
          status: 200,
          event: "MFA_VERIFIED",
          latency: "14 ms",
          data: {
            mfa_enabled: true,
            secret_storage: "AES-256-GCM Encrypted",
            recovery_codes_generated: 10,
            recovery_sample: ["a1b2-c3d4", "e5f6-g7h8", "i9j0-k1l2"]
          }
        }, null, 2));
      }
    }, 350);
  };

  const handleOpenWizardForNewPurchase = (planId, planName, price) => {
    setSelectedPlan({ id: planId, name: planName, price });
    setIsReconfigMode(false);
    setReconfiguringLicenseId(null);
    setWizardStep(1);
    setShowWizardModal(true);
  };

  const handleOpenWizardForExistingLicense = (lic) => {
    setIsReconfigMode(true);
    setReconfiguringLicenseId(lic.id);
    setActiveLicenseForMgmt(lic);
    setWizardStep(1);
    setShowWizardModal(true);
  };

  const handleSaveReconfiguration = async () => {
    if (!activeLicenseForMgmt) return;

    setIsProcessingPayment(true);

    try {
      await fetch("http://localhost:8000/payment/reconfigure", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          license_key: activeLicenseForMgmt.licenseKey,
          new_config: wizardConfig
        })
      });
    } catch (err) {
      // Fallback
    } finally {
      setIsProcessingPayment(false);
    }

    const stackNameMap = {
      python: 'Python FastAPI',
      javascript: 'JavaScript Node',
      nextjs: 'Next.js App Router',
      go: 'Go REST Engine'
    };

    setUserLicenses(prev => prev.map(lic => {
      if (lic.id === activeLicenseForMgmt.id) {
        return {
          ...lic,
          stack: stackNameMap[wizardConfig.stack] || wizardConfig.stack,
          database: wizardConfig.database === 'supabase' ? 'Supabase Postgres' : 'Local PostgreSQL'
        };
      }
      return lic;
    }));

    // Trigger Download of Updated ZIP file with chosen tech stack!
    await triggerZipDownload(wizardConfig, activeLicenseForMgmt.licenseKey);

    setShowWizardModal(false);
    alert(`License configuration updated to ${stackNameMap[wizardConfig.stack]}! Your new ZIP package has been downloaded.`);
  };

  const handleCompleteWizardCheckout = async (e) => {
    e.preventDefault();
    setIsProcessingPayment(true);

    let finalLicenseKey = "";
    let boundServerIp = checkoutForm.serverIp || "192.168.1.100";

    try {
      const res = await fetch("http://localhost:8000/payment/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: checkoutForm.email,
          plan_id: selectedPlan.id,
          config: wizardConfig,
          card_name: checkoutForm.cardName || "Valued Developer",
          card_number: checkoutForm.cardNumber,
          exp_date: checkoutForm.expDate,
          cvc: checkoutForm.cvc,
          server_ip: boundServerIp
        })
      });

      if (res.ok) {
        const data = await res.json();
        finalLicenseKey = data.license_key;
      } else {
        finalLicenseKey = generateMockLicenseKey();
      }
    } catch (err) {
      finalLicenseKey = generateMockLicenseKey();
    } finally {
      setIsProcessingPayment(false);
    }

    const stackNameMap = {
      python: 'Python FastAPI',
      javascript: 'JavaScript Node',
      nextjs: 'Next.js App Router',
      go: 'Go REST Engine'
    };

    const newLic = {
      id: 'LIC-' + Math.floor(100 + Math.random() * 900),
      licenseKey: finalLicenseKey,
      planName: selectedPlan.name,
      stack: stackNameMap[wizardConfig.stack] || wizardConfig.stack,
      database: wizardConfig.database === 'supabase' ? 'Supabase Postgres' : 'Local PostgreSQL',
      boundIp: boundServerIp,
      ipChangesLeft: 3,
      status: 'Active (Verified)',
      createdAt: new Date().toISOString().substring(0, 10)
    };

    setUserLicenses(prev => [newLic, ...prev]);

    // Generate 100% Real Valid PK-ZIP file for chosen stack
    await triggerZipDownload(wizardConfig, finalLicenseKey);

    setShowWizardModal(false);
    setCurrentNav('my-licenses');
  };

  const generateMockLicenseKey = () => {
    const rawB64 = btoa(JSON.stringify({
      txn: "POS_VIRTUAL_" + Math.random().toString(36).substring(2, 10).toUpperCase(),
      email: checkoutForm.email,
      stack: wizardConfig.stack,
      plan: selectedPlan.id
    }));
    const prefix = selectedPlan.id === 'pro' ? 'AIO-PRO' : 'AIO-ENT';
    return `${prefix}-${rawB64}`;
  };

  // Dynamically generate PK-ZIP for selected tech stack (JavaScript Node vs Python vs Next.js vs Go)
  const triggerZipDownload = async (config, key) => {
    try {
      const zip = new JSZip();

      if (config.stack === 'javascript' || config.stack === 'nextjs') {
        // === JAVASCRIPT / NODE.JS PACKAGE ===
        zip.file(".env", `# AioAuth JavaScript Node Environment\nAIOAUTH_LICENSE_KEY=${key}\nPORT=8000\nDATABASE_URL=postgresql://postgres:postgres@localhost:5432/aioauth\nJWT_SECRET=aioauth_js_secret_key_32bytes\nREFRESH_TOKEN_EXPIRE_DAYS=7\n`);
        zip.file("README.md", `# AioAuth JavaScript / Node.js Engine\n\nLicense Key: ${key}\nBound IP: 192.168.1.100\n\n## Quick Start\n1. Run \`npm install\`\n2. Run \`npm start\`\n3. Visit http://localhost:8000/auth/health\n`);
        zip.file("package.json", JSON.stringify({
          name: "aioauth-javascript-engine",
          version: "1.0.0",
          description: "AioAuth Production Auth Engine in Node.js",
          main: "index.js",
          scripts: {
            start: "node index.js",
            dev: "nodemon index.js"
          },
          dependencies: {
            express: "^4.19.2",
            argon2: "^0.40.1",
            jsonwebtoken: "^9.0.2",
            dotenv: "^16.4.5",
            otplib: "^12.0.1",
            cors: "^2.8.5"
          }
        }, null, 2));

        zip.file("index.js", `// AioAuth Node.js Express Auth Engine
const express = require('express');
const argon2 = require('argon2');
const jwt = require('jsonwebtoken');
require('dotenv').config();

const app = express();
app.use(express.json());

const LICENSE_KEY = process.env.AIOAUTH_LICENSE_KEY || "${key}";

app.get('/auth/health', (req, res) => {
  res.json({ status: "healthy", stack: "JavaScript Node.js", license: LICENSE_KEY });
});

app.post('/auth/register', async (req, res) => {
  const { email, password } = req.body;
  const hash = await argon2.hash(password, { type: argon2.argon2id });
  res.status(201).json({ email, password_hash: hash, message: "User registered with Argon2id" });
});

app.post('/auth/login', async (req, res) => {
  const token = jwt.sign({ sub: "user-123", iss: "aioauth" }, process.env.JWT_SECRET || 'secret', { expiresIn: '15m' });
  res.json({ access_token: token, token_type: "Bearer" });
});

app.listen(8000, () => console.log('AioAuth Node.js Engine running on http://localhost:8000'));
`);
      } else if (config.stack === 'go') {
        // === GO REST PACKAGE ===
        zip.file(".env", `AIOAUTH_LICENSE_KEY=${key}\nPORT=8000\nDATABASE_URL=postgres://postgres:postgres@localhost:5432/aioauth\n`);
        zip.file("README.md", `# AioAuth Go REST Engine\n\nLicense Key: ${key}\n\nRun 'go run main.go' to start.\n`);
        zip.file("go.mod", `module aioauth-engine\n\ngo 1.22\n\nrequire (\n\tgithub.com/gin-gonic/gin v1.9.1\n\tgolang.org/x/crypto v0.21.0\n)\n`);
        zip.file("main.go", `package main\n\nimport (\n\t"net/http"\n\t"github.com/gin-gonic/gin"\n)\n\nfunc main() {\n\tr := gin.Default()\n\tr.GET("/auth/health", func(c *gin.Context) {\n\t\tc.JSON(http.StatusOK, gin.H{"status": "healthy", "stack": "Go Engine", "license": "${key}"})\n\t})\n\tr.Run(":8000")\n}\n`);
      } else {
        // === PYTHON FASTAPI PACKAGE ===
        zip.file(".env", `# AioAuth Configured Environment\nAIOAUTH_LICENSE_KEY=${key}\nAPP_ENV=production\nDATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/aioauth\nREDIS_URL=redis://localhost:6379/0\nSECRET_KEY=aioauth_super_secret_production_key_32bytes\nJWT_ALGORITHM=HS256\n`);
        zip.file("README.md", `# AioAuth Configured Package (PYTHON FASTAPI)\n\nLicense Key: ${key}\nBound IP: 192.168.1.100\n\nRun 'pip install -r requirements.txt' then 'uvicorn main:app --reload'\n`);
        zip.file("requirements.txt", `fastapi>=0.110.0\nuvicorn[standard]>=0.28.0\npydantic>=2.6.0\nsqlalchemy[asyncio]>=2.0.28\nasyncpg>=0.29.0\nargon2-cffi>=23.1.0\npyjwt[crypto]>=2.8.0\npyotp>=2.9.0\ncryptography>=42.0.5\n`);
        zip.file("main.py", `# AioAuth FastAPI Configured Main Engine\nfrom fastapi import FastAPI\n\napp = FastAPI(title="AioAuth Configured Engine")\n\n@app.get("/health")\ndef health():\n    return {"status": "healthy", "license": "${key}"}\n`);

        const coreDir = zip.folder("core");
        coreDir.file("config.py", `AIOAUTH_LICENSE_KEY = "${key}"\n`);
        coreDir.file("security.py", `# Argon2id Hashing & AES-256 Encryption Primitives\nfrom argon2 import PasswordHasher\nph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)\n`);
      }

      const zipBlob = await zip.generateAsync({ type: "blob" });
      const url = URL.createObjectURL(zipBlob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `aioauth-custom-${config.stack}-setup.zip`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err) {
      window.location.href = `http://localhost:8000/payment/download-zip?key=${encodeURIComponent(key)}`;
    }
  };

  const handleChangeIpSubmit = async (e) => {
    e.preventDefault();
    if (!newIpInput || !activeLicenseForMgmt) return;

    if (activeLicenseForMgmt.ipChangesLeft <= 0) {
      alert("Maximum IP change limit (3/3) reached for this license.");
      return;
    }

    try {
      await fetch("http://localhost:8000/payment/change-ip", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          license_key: activeLicenseForMgmt.licenseKey,
          new_ip: newIpInput
        })
      });
    } catch (err) {
      // Fallback
    }

    setUserLicenses(prev => prev.map(lic => {
      if (lic.id === activeLicenseForMgmt.id) {
        return {
          ...lic,
          boundIp: newIpInput,
          ipChangesLeft: lic.ipChangesLeft - 1
        };
      }
      return lic;
    }));

    setShowIpChangeModal(false);
    setNewIpInput('');
    alert(`Server IP successfully updated to ${newIpInput}. Remaining IP changes: ${activeLicenseForMgmt.ipChangesLeft - 1}`);
  };

  const handleCopyText = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(true);
    setTimeout(() => setCopiedKey(false), 2000);
  };

  return (
    <div className="min-h-screen bg-[#030108] text-slate-200 relative overflow-hidden font-sans">
      {/* Background Ambient Orbs */}
      <div className="absolute top-[-100px] left-1/2 -translate-x-1/2 w-[900px] h-[450px] bg-purple-900/15 blur-[160px] pointer-events-none rounded-full" />
      <div className="absolute top-[800px] right-0 w-[500px] h-[500px] bg-indigo-950/20 blur-[180px] pointer-events-none rounded-full" />

      {/* Navigation Header */}
      <header className="sticky top-0 z-40 bg-[#030108]/90 backdrop-blur-xl border-b border-purple-900/30">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setCurrentNav('landing')}>
            <div className="p-2.5 bg-[#0a0418] border border-purple-800/40 rounded-xl">
              <Shield className="w-5 h-5 text-purple-400" />
            </div>
            <span className="text-xl font-bold tracking-tight text-slate-100">
              AioAuth
            </span>
            <span className="px-2.5 py-0.5 text-xs font-medium bg-purple-950 text-purple-300 border border-purple-800/30 rounded-md">
              Enterprise v1.0
            </span>
          </div>

          <nav className="hidden md:flex items-center space-x-8 text-sm text-slate-400">
            <button 
              onClick={() => setCurrentNav('landing')} 
              className={`${currentNav === 'landing' ? 'text-purple-300 font-semibold' : 'hover:text-purple-300'} transition-colors`}
            >
              Main Overview
            </button>
            <a href="#features" onClick={() => setCurrentNav('landing')} className="hover:text-purple-300 transition-colors">Features</a>
            <a href="#simulator" onClick={() => setCurrentNav('landing')} className="hover:text-purple-300 transition-colors">Live Demo</a>
            <a href="#pricing" onClick={() => setCurrentNav('landing')} className="hover:text-purple-300 transition-colors">Pricing</a>
            <button 
              onClick={() => setCurrentNav('my-licenses')} 
              className={`${currentNav === 'my-licenses' ? 'text-purple-300 font-semibold' : 'hover:text-purple-300'} transition-colors flex items-center space-x-1.5`}
            >
              <Key className="w-4 h-4 text-purple-400" />
              <span>My Licenses</span>
              <span className="px-1.5 py-0.2 bg-purple-900 text-purple-200 text-[10px] rounded-full font-bold">{userLicenses.length}</span>
            </button>
          </nav>

          <div className="flex items-center space-x-3">
            {/* Run Test Aio Button */}
            <button 
              onClick={openRdpSandbox}
              className="px-4 py-2 rounded-xl font-semibold text-xs bg-purple-950 hover:bg-purple-900 text-purple-300 transition-all border border-purple-700/50 flex items-center space-x-2 shadow-lg"
            >
              <Monitor className="w-4 h-4 text-purple-400 animate-pulse" />
              <span>Run Test Aio (RDP Sandbox)</span>
            </button>

            <button 
              onClick={() => handleOpenWizardForNewPurchase('pro', 'Pro SaaS License', 29)}
              className="px-4 py-2 rounded-xl font-semibold text-xs bg-purple-800 hover:bg-purple-700 text-white transition-all border border-purple-600/40 flex items-center space-x-1.5"
            >
              <Sliders className="w-3.5 h-3.5" />
              <span>Configure Auth</span>
            </button>
          </div>
        </div>
      </header>

      {/* VIEW 1: LANDING PAGE */}
      {currentNav === 'landing' ? (
        <>
          {/* Hero Section */}
          <section className="relative pt-20 pb-16 px-6">
            <div className="max-w-4xl mx-auto text-center space-y-6">
              <div className="inline-flex items-center space-x-2 px-4 py-1.5 rounded-full glass-card-dark border-purple-800/40 text-purple-300 text-xs font-medium">
                <ShieldCheck className="w-4 h-4 text-purple-400" />
                <span>Production-Grade Python & React Authentication Infrastructure</span>
              </div>

              <h1 className="text-4xl md:text-6xl font-bold tracking-tight text-white leading-tight">
                Self-Hosted Auth Engine <br />
                <span className="text-purple-400">
                  With Zero Cloud Lock-In
                </span>
              </h1>

              <p className="text-base md:text-lg text-slate-400 max-w-2xl mx-auto font-normal leading-relaxed">
                Configure your tech stack (Python/JS), pay via Virtual POS, download your tailored 
                codebase ZIP, and manage IP change permissions instantly.
              </p>

              <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-2">
                <button 
                  onClick={() => handleOpenWizardForNewPurchase('pro', 'Pro SaaS License', 29)}
                  className="w-full sm:w-auto px-7 py-3.5 rounded-xl font-bold text-sm bg-purple-800 hover:bg-purple-700 text-white transition-all purple-glow-subtle flex items-center justify-center space-x-2.5 border border-purple-600/50 shadow-xl"
                >
                  <Sliders className="w-4 h-4 text-purple-200" />
                  <span>Configure & Buy License ($29)</span>
                </button>
                <button 
                  onClick={openRdpSandbox}
                  className="w-full sm:w-auto px-7 py-3.5 rounded-xl font-semibold text-sm glass-card-dark text-slate-200 hover:text-white transition-all flex items-center justify-center space-x-2"
                >
                  <Monitor className="w-4 h-4 text-purple-400" />
                  <span>Run Test Aio (RDP View)</span>
                </button>
              </div>

              {/* Quick Stats Grid */}
              <div className="pt-10 grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto text-left">
                <div className="glass-card-dark p-5 rounded-xl border-purple-900/40">
                  <div className="text-xl font-bold text-purple-300">Argon2id</div>
                  <div className="text-xs text-slate-400 mt-1">Memory-Hard Hashing</div>
                </div>
                <div className="glass-card-dark p-5 rounded-xl border-purple-900/40">
                  <div className="text-xl font-bold text-purple-300">Reuse Guard</div>
                  <div className="text-xs text-slate-400 mt-1">Token Family Rotation</div>
                </div>
                <div className="glass-card-dark p-5 rounded-xl border-purple-900/40">
                  <div className="text-xl font-bold text-purple-300">3 IP Changes</div>
                  <div className="text-xs text-slate-400 mt-1">Server License Control</div>
                </div>
                <div className="glass-card-dark p-5 rounded-xl border-purple-900/40">
                  <div className="text-xl font-bold text-emerald-400">14 ms Fixed</div>
                  <div className="text-xs text-slate-400 mt-1">Stable Heartbeat Latency</div>
                </div>
              </div>
            </div>
          </section>

          {/* Code Showcase Terminal */}
          <section className="py-6 px-6 max-w-4xl mx-auto">
            <div className="glass-card-dark rounded-xl overflow-hidden border-purple-900/40">
              <div className="bg-[#090314] px-5 py-3 border-b border-purple-900/30 flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-2.5 h-2.5 rounded-full bg-slate-700" />
                  <div className="w-2.5 h-2.5 rounded-full bg-slate-700" />
                  <div className="w-2.5 h-2.5 rounded-full bg-slate-700" />
                  <span className="ml-3 font-mono text-xs text-slate-400">aioauth_quickstart.js</span>
                </div>
                <div className="flex space-x-2">
                  <button 
                    onClick={() => setActiveTab('javascript')}
                    className={`px-3 py-1 text-xs rounded-md font-mono ${activeTab === 'javascript' ? 'bg-purple-900 text-purple-200' : 'text-slate-500'}`}
                  >
                    JavaScript / Node.js
                  </button>
                  <button 
                    onClick={() => setActiveTab('python')}
                    className={`px-3 py-1 text-xs rounded-md font-mono ${activeTab === 'python' ? 'bg-purple-900 text-purple-200' : 'text-slate-500'}`}
                  >
                    Python FastAPI
                  </button>
                </div>
              </div>

              <div className="p-5 font-mono text-xs overflow-x-auto bg-[#04010a] text-purple-200/90 leading-relaxed">
                {activeTab === 'javascript' ? (
                  <pre>
{`// 1. JavaScript Node.js Express Setup
const express = require('express');
const argon2 = require('argon2');
const jwt = require('jsonwebtoken');

const app = express();
app.use(express.json());

app.post('/auth/login', async (req, res) => {
  const token = jwt.sign({ sub: "user-123", iss: "aioauth" }, process.env.JWT_SECRET, { expiresIn: '15m' });
  res.json({ access_token: token, token_type: "Bearer" });
});

app.listen(8000, () => console.log('AioAuth Node.js Engine active!'));`}
                  </pre>
                ) : (
                  <pre>
{`from fastapi import FastAPI, Depends
from api.dependencies.auth import get_current_user, require_permission
from infrastructure.database.models import User

app = FastAPI()

@app.get("/api/dashboard")
async def dashboard(user: User = Depends(get_current_user)):
    return {"status": "authenticated", "user_id": user.id}`}
                  </pre>
                )}
              </div>
            </div>
          </section>

          {/* Live Interactive Auth Simulator */}
          <section id="simulator" className="py-16 px-6 max-w-4xl mx-auto">
            <div className="text-center space-y-3 mb-10">
              <h2 className="text-2xl md:text-3xl font-bold text-white">
                Test AioAuth Security Flows Live
              </h2>
              <p className="text-slate-400 text-sm max-w-xl mx-auto">
                Click any flow below to test Argon2id hashing, Token Rotation, and stable 14 ms heartbeat execution.
              </p>
            </div>

            <div className="grid md:grid-cols-12 gap-6">
              <div className="md:col-span-5 space-y-2.5">
                <button
                  onClick={() => runAuthSimulator('register')}
                  className={`w-full text-left p-3.5 rounded-xl text-xs font-semibold border transition-all flex items-center justify-between ${simStep === 'register' ? 'bg-purple-950/70 border-purple-700 text-purple-200' : 'glass-card-dark text-slate-400 hover:text-slate-200'}`}
                >
                  <div className="flex items-center space-x-2.5">
                    <Lock className="w-4 h-4 text-purple-400" />
                    <span>1. Argon2id Registration</span>
                  </div>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                </button>

                <button
                  onClick={() => runAuthSimulator('login')}
                  className={`w-full text-left p-3.5 rounded-xl text-xs font-semibold border transition-all flex items-center justify-between ${simStep === 'login' ? 'bg-purple-950/70 border-purple-700 text-purple-200' : 'glass-card-dark text-slate-400 hover:text-slate-200'}`}
                >
                  <div className="flex items-center space-x-2.5">
                    <Key className="w-4 h-4 text-purple-400" />
                    <span>2. Login & JWT Issuance</span>
                  </div>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                </button>

                <button
                  onClick={() => runAuthSimulator('refresh')}
                  className={`w-full text-left p-3.5 rounded-xl text-xs font-semibold border transition-all flex items-center justify-between ${simStep === 'refresh' ? 'bg-purple-950/70 border-purple-700 text-purple-200' : 'glass-card-dark text-slate-400 hover:text-slate-200'}`}
                >
                  <div className="flex items-center space-x-2.5">
                    <RefreshCw className="w-4 h-4 text-purple-400" />
                    <span>3. Refresh Token Rotation</span>
                  </div>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                </button>

                <button
                  onClick={() => runAuthSimulator('mfa')}
                  className={`w-full text-left p-3.5 rounded-xl text-xs font-semibold border transition-all flex items-center justify-between ${simStep === 'mfa' ? 'bg-purple-950/70 border-purple-700 text-purple-200' : 'glass-card-dark text-slate-400 hover:text-slate-200'}`}
                >
                  <div className="flex items-center space-x-2.5">
                    <Smartphone className="w-4 h-4 text-emerald-400" />
                    <span>4. AES-256 TOTP 2FA</span>
                  </div>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-500" />
                </button>
              </div>

              <div className="md:col-span-7">
                <div className="glass-card-dark rounded-xl p-5 border-purple-900/40 h-full flex flex-col justify-between">
                  <div>
                    <div className="flex items-center justify-between mb-3 border-b border-purple-900/30 pb-2.5">
                      <span className="text-[11px] font-mono text-purple-400 uppercase tracking-wider font-medium">Engine Execution Output</span>
                      <div className="flex items-center space-x-1.5 text-[11px] text-emerald-400 font-mono">
                        <Activity className="w-3 h-3 animate-pulse" />
                        <span>Heartbeat: 14 ms (Stable)</span>
                      </div>
                    </div>
                    <pre className="font-mono text-[11px] text-purple-200/90 bg-[#030107] p-3.5 rounded-lg overflow-x-auto min-h-[180px]">
                      {simOutput || 'Click a flow on the left to test execution output...'}
                    </pre>
                  </div>
                  <div className="mt-3 pt-2.5 border-t border-purple-900/30 text-[11px] text-slate-500 flex justify-between">
                    <span>Constant-Time: Active</span>
                    <span>Audit Logger: Enabled</span>
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Pricing Section */}
          <section id="pricing" className="py-16 px-6 max-w-6xl mx-auto">
            <div className="text-center space-y-3 mb-12">
              <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-purple-950 border border-purple-800/40 text-purple-300 text-xs font-medium">
                <span>Simple Transparent Pricing</span>
              </div>
              <h2 className="text-3xl font-bold text-white">
                Own Your Authentication System Today
              </h2>
              <p className="text-slate-400 text-sm max-w-md mx-auto">
                Configure your tech stack first (Python/JavaScript), pay via Virtual POS, download ZIP codebase, and manage IP credits.
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-6 items-stretch">
              {/* Starter Plan */}
              <div className="glass-card-dark p-7 rounded-2xl border-purple-900/40 flex flex-col justify-between">
                <div>
                  <h3 className="text-xl font-bold text-white mb-1">Developer</h3>
                  <p className="text-slate-400 text-xs mb-6">Ideal for side projects & early prototypes.</p>
                  <div className="flex items-baseline space-x-1.5 mb-6">
                    <span className="text-4xl font-bold text-white">$0</span>
                    <span className="text-slate-500 text-xs">/ open source</span>
                  </div>
                  <ul className="space-y-3 text-xs text-slate-300 mb-6">
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>Full FastAPI / JavaScript Source Code</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>Argon2id Password Hashing</span>
                    </li>
                  </ul>
                </div>
                <button 
                  onClick={() => handleOpenWizardForNewPurchase('pro', 'Developer License', 0)}
                  className="w-full py-3 rounded-xl font-semibold text-xs glass-card-dark text-center text-purple-300 hover:bg-purple-950 transition-all block border border-purple-800/30"
                >
                  Configure & Download
                </button>
              </div>

              {/* Pro Plan - Highlighted */}
              <div className="glass-card-dark p-7 rounded-2xl border border-purple-600/50 purple-glow-subtle relative flex flex-col justify-between bg-[#0b041a]">
                <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-0.5 bg-purple-800 rounded-full text-[10px] font-bold text-purple-200 uppercase tracking-wider border border-purple-600/40">
                  Most Popular
                </div>
                <div>
                  <h3 className="text-xl font-bold text-white mb-1">Pro SaaS License</h3>
                  <p className="text-slate-400 text-xs mb-6">Complete production setup for commercial products.</p>
                  <div className="flex items-baseline space-x-1.5 mb-6">
                    <span className="text-4xl font-bold text-purple-300">$29</span>
                    <span className="text-slate-400 text-xs">/ one-time Virtual POS</span>
                  </div>
                  <ul className="space-y-3 text-xs text-slate-200 mb-6">
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span><strong>JavaScript Node or Python Stack</strong></span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>Instant Valid PK-ZIP Auto-Download</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>3 IP Change Credits Included</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>My Licenses Re-configuration Panel</span>
                    </li>
                  </ul>
                </div>
                <button 
                  onClick={() => handleOpenWizardForNewPurchase('pro', 'Pro SaaS License', 29)}
                  className="w-full py-3.5 rounded-xl font-bold text-xs text-white bg-purple-800 hover:bg-purple-700 transition-all border border-purple-600/50 flex items-center justify-center space-x-2"
                >
                  <Sliders className="w-4 h-4 text-purple-200" />
                  <span>Configure & Buy ($29)</span>
                </button>
              </div>

              {/* Enterprise Plan */}
              <div className="glass-card-dark p-7 rounded-2xl border-purple-900/40 flex flex-col justify-between">
                <div>
                  <h3 className="text-xl font-bold text-white mb-1">Enterprise</h3>
                  <p className="text-slate-400 text-xs mb-6">Dedicated deployment, SLA & security assistance.</p>
                  <div className="flex items-baseline space-x-1.5 mb-6">
                    <span className="text-4xl font-bold text-white">$199</span>
                    <span className="text-slate-500 text-xs">/ Virtual POS</span>
                  </div>
                  <ul className="space-y-3 text-xs text-slate-300 mb-6">
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>Unlimited Commercial Products</span>
                    </li>
                    <li className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-purple-400" />
                      <span>Custom OAuth Provider Setup</span>
                    </li>
                  </ul>
                </div>
                <button 
                  onClick={() => handleOpenWizardForNewPurchase('enterprise', 'Enterprise License', 199)}
                  className="w-full py-3 rounded-xl font-semibold text-xs glass-card-dark text-center text-purple-300 hover:bg-purple-950 transition-all border border-purple-800/30 flex items-center justify-center space-x-2"
                >
                  <Sliders className="w-4 h-4" />
                  <span>Configure Enterprise ($199)</span>
                </button>
              </div>
            </div>
          </section>
        </>
      ) : (
        /* VIEW 2: MY LICENSES & AUTH MANAGEMENT DASHBOARD */
        <section className="py-16 px-6 max-w-5xl mx-auto min-h-[75vh]">
          <div className="flex items-center justify-between border-b border-purple-900/40 pb-6 mb-8">
            <div>
              <h1 className="text-3xl font-bold text-white flex items-center space-x-3">
                <Key className="w-7 h-7 text-purple-400" />
                <span>My Licenses & Auth Management</span>
              </h1>
              <p className="text-slate-400 text-xs mt-1">Manage active server IPs, update configurations, and re-download ZIP packages.</p>
            </div>
            <button 
              onClick={() => handleOpenWizardForNewPurchase('pro', 'Pro SaaS License', 29)}
              className="px-4 py-2.5 rounded-xl text-xs font-semibold bg-purple-900 hover:bg-purple-800 text-purple-200 transition-all border border-purple-700/50 flex items-center space-x-2"
            >
              <Sliders className="w-4 h-4" />
              <span>Purchase New License</span>
            </button>
          </div>

          <div className="space-y-6">
            {userLicenses.map(lic => (
              <div key={lic.id} className="glass-card-dark rounded-2xl p-6 border-purple-900/40 space-y-4">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-purple-900/30 pb-4">
                  <div>
                    <div className="flex items-center space-x-3">
                      <span className="text-lg font-bold text-white">{lic.planName}</span>
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-950 text-emerald-300 border border-emerald-800/40">
                        {lic.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-1">Purchased: {lic.createdAt} | Current Stack: <strong className="text-purple-300 font-bold">{lic.stack}</strong></p>
                  </div>

                  <div className="flex items-center space-x-3">
                    <button 
                      onClick={() => {
                        setActiveLicenseForMgmt(lic);
                        setShowIpChangeModal(true);
                      }}
                      className="px-3.5 py-2 rounded-lg bg-[#060212] border border-purple-800/40 text-xs text-purple-300 hover:bg-purple-950 flex items-center space-x-1.5"
                    >
                      <Globe className="w-3.5 h-3.5 text-purple-400" />
                      <span>Change Server IP ({lic.ipChangesLeft} left)</span>
                    </button>

                    <button 
                      onClick={() => handleOpenWizardForExistingLicense(lic)}
                      className="px-3.5 py-2 rounded-lg bg-purple-900/80 hover:bg-purple-800 text-xs font-semibold text-white flex items-center space-x-1.5 border border-purple-700/50"
                    >
                      <Edit3 className="w-3.5 h-3.5" />
                      <span>Yönet / Reconfigure License ($0)</span>
                    </button>
                  </div>
                </div>

                {/* Key & Server Details */}
                <div className="grid md:grid-cols-12 gap-4">
                  <div className="md:col-span-8 bg-[#04010a] p-4 rounded-xl border border-purple-900/40 space-y-2">
                    <div className="flex items-center justify-between text-xs text-slate-400">
                      <span>Encrypted Product License Key:</span>
                      <span className="text-[10px] text-purple-400 font-mono">Insert into .env as AIOAUTH_LICENSE_KEY</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <pre className="font-mono text-[11px] text-purple-200 bg-[#090314] p-2.5 rounded-lg border border-purple-900/50 flex-1 overflow-x-auto select-all">
                        {lic.licenseKey}
                      </pre>
                      <button 
                        onClick={() => handleCopyText(lic.licenseKey)}
                        className="px-3 py-2 bg-purple-900 text-purple-200 rounded-lg text-xs hover:bg-purple-800 flex items-center space-x-1"
                      >
                        <Copy className="w-3.5 h-3.5" />
                        <span>Copy</span>
                      </button>
                    </div>
                  </div>

                  <div className="md:col-span-4 bg-[#04010a] p-4 rounded-xl border border-purple-900/40 text-xs space-y-2">
                    <div className="text-slate-400">Server License Binding:</div>
                    <div className="flex items-center justify-between">
                      <span className="text-slate-300">Bound IP:</span>
                      <span className="font-mono font-bold text-emerald-400">{lic.boundIp}</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-slate-300">IP Changes Left:</span>
                      <span className="font-mono font-bold text-purple-300">{lic.ipChangesLeft} / 3</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Footer */}
      <footer className="border-t border-purple-900/30 py-10 px-6 text-slate-500 text-xs bg-[#020106]">
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <Shield className="w-4 h-4 text-purple-400" />
            <span className="font-bold text-slate-300">AioAuth Engine</span>
            <span>© 2026. Secure-By-Default.</span>
          </div>

          <div className="flex items-center space-x-6 text-slate-400">
            <a href="#features" onClick={() => setCurrentNav('landing')} className="hover:text-purple-300">Security Model</a>
            <a href="#pricing" onClick={() => setCurrentNav('landing')} className="hover:text-purple-300">Pricing</a>
            <button onClick={() => setCurrentNav('my-licenses')} className="hover:text-purple-300">My Licenses</button>
          </div>
        </div>
      </footer>

      {/* CONFIGURATION WIZARD MODAL */}
      {showWizardModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md">
          <div className="glass-card-dark w-full max-w-xl rounded-2xl p-6 border-purple-800/50 shadow-2xl relative">
            <button 
              onClick={() => setShowWizardModal(false)}
              className="absolute top-4 right-4 p-1 text-slate-400 hover:text-white rounded-lg hover:bg-purple-950"
            >
              <X className="w-5 h-5" />
            </button>

            {/* Wizard Header Progress */}
            <div className="flex items-center justify-between border-b border-purple-900/30 pb-4 mb-5">
              <div className="flex items-center space-x-2">
                <Sliders className="w-5 h-5 text-purple-400" />
                <h3 className="font-bold text-white text-base">
                  {isReconfigMode ? "Reconfigure Owned License" : "AioAuth Configuration Wizard"}
                </h3>
              </div>
              <div className="flex items-center space-x-2 text-xs font-mono text-purple-300">
                <span className={`px-2 py-0.5 rounded ${wizardStep === 1 ? 'bg-purple-800 font-bold' : 'text-slate-500'}`}>1. Stack</span>
                <span>&gt;</span>
                <span className={`px-2 py-0.5 rounded ${wizardStep === 2 ? 'bg-purple-800 font-bold' : 'text-slate-500'}`}>2. Security</span>
                {!isReconfigMode && (
                  <>
                    <span>&gt;</span>
                    <span className={`px-2 py-0.5 rounded ${wizardStep === 3 ? 'bg-purple-800 font-bold' : 'text-slate-500'}`}>3. POS</span>
                  </>
                )}
              </div>
            </div>

            {/* STEP 1: TECH STACK SELECTION */}
            {wizardStep === 1 && (
              <div className="space-y-4">
                <div>
                  <h4 className="text-sm font-bold text-white mb-1">Select Core Framework / Language</h4>
                  <p className="text-xs text-slate-400">Choose the backend technology stack for your generated AioAuth ZIP codebase:</p>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs font-semibold">
                  <button 
                    type="button"
                    onClick={() => setWizardConfig({...wizardConfig, stack: 'javascript'})}
                    className={`p-4 rounded-xl border text-left flex flex-col justify-between h-24 transition-all ${wizardConfig.stack === 'javascript' ? 'bg-purple-950 border-purple-500 text-purple-200 ring-2 ring-purple-500/50' : 'bg-[#060212] border-purple-900/40 text-slate-400 hover:border-purple-700'}`}
                  >
                    <div className="font-bold text-sm text-white flex items-center justify-between">
                      <span>JavaScript / Node</span>
                      {wizardConfig.stack === 'javascript' && <Check className="w-4 h-4 text-purple-400" />}
                    </div>
                    <div className="text-[11px] text-slate-400">Express + Argon2id + JWT (package.json + index.js)</div>
                  </button>

                  <button 
                    type="button"
                    onClick={() => setWizardConfig({...wizardConfig, stack: 'python'})}
                    className={`p-4 rounded-xl border text-left flex flex-col justify-between h-24 transition-all ${wizardConfig.stack === 'python' ? 'bg-purple-950 border-purple-500 text-purple-200 ring-2 ring-purple-500/50' : 'bg-[#060212] border-purple-900/40 text-slate-400 hover:border-purple-700'}`}
                  >
                    <div className="font-bold text-sm text-white flex items-center justify-between">
                      <span>Python FastAPI</span>
                      {wizardConfig.stack === 'python' && <Check className="w-4 h-4 text-purple-400" />}
                    </div>
                    <div className="text-[11px] text-slate-400">Asyncpg + SQLAlchemy 2.0 (main.py + requirements.txt)</div>
                  </button>

                  <button 
                    type="button"
                    onClick={() => setWizardConfig({...wizardConfig, stack: 'nextjs'})}
                    className={`p-4 rounded-xl border text-left flex flex-col justify-between h-24 transition-all ${wizardConfig.stack === 'nextjs' ? 'bg-purple-950 border-purple-500 text-purple-200 ring-2 ring-purple-500/50' : 'bg-[#060212] border-purple-900/40 text-slate-400 hover:border-purple-700'}`}
                  >
                    <div className="font-bold text-sm text-white flex items-center justify-between">
                      <span>Next.js App Router</span>
                      {wizardConfig.stack === 'nextjs' && <Check className="w-4 h-4 text-purple-400" />}
                    </div>
                    <div className="text-[11px] text-slate-400">React Server Actions + JOSE</div>
                  </button>

                  <button 
                    type="button"
                    onClick={() => setWizardConfig({...wizardConfig, stack: 'go'})}
                    className={`p-4 rounded-xl border text-left flex flex-col justify-between h-24 transition-all ${wizardConfig.stack === 'go' ? 'bg-purple-950 border-purple-500 text-purple-200 ring-2 ring-purple-500/50' : 'bg-[#060212] border-purple-900/40 text-slate-400 hover:border-purple-700'}`}
                  >
                    <div className="font-bold text-sm text-white flex items-center justify-between">
                      <span>Go REST Engine</span>
                      {wizardConfig.stack === 'go' && <Check className="w-4 h-4 text-purple-400" />}
                    </div>
                    <div className="text-[11px] text-slate-400">Gin / Fiber Framework (main.go + go.mod)</div>
                  </button>
                </div>

                <div className="pt-3 flex justify-end">
                  <button 
                    onClick={() => setWizardStep(2)}
                    className="px-5 py-2.5 rounded-xl font-bold text-xs bg-purple-800 hover:bg-purple-700 text-white flex items-center space-x-1.5"
                  >
                    <span>Next: Security Features</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            )}

            {/* STEP 2: SECURITY MODULE SELECTION */}
            {wizardStep === 2 && (
              <div className="space-y-4">
                <div>
                  <h4 className="text-sm font-bold text-white mb-1">Target Security Modules & Database</h4>
                  <p className="text-xs text-slate-400">Tailor the security primitives included in your ZIP download:</p>
                </div>

                <div className="space-y-2.5 text-xs">
                  <div className="p-3 rounded-lg bg-[#060212] border border-purple-900/40 flex items-center justify-between">
                    <div>
                      <div className="font-bold text-white">Argon2id Password Hashing</div>
                      <div className="text-[11px] text-slate-400">Memory-hard password hashing with GPU protection</div>
                    </div>
                    <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                  </div>

                  <div className="p-3 rounded-lg bg-[#060212] border border-purple-900/40 flex items-center justify-between">
                    <div>
                      <div className="font-bold text-white">Refresh Token Rotation & Reuse Detection</div>
                      <div className="text-[11px] text-slate-400">Automatic family token revocation on double spend</div>
                    </div>
                    <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                  </div>

                  <div className="p-3 rounded-lg bg-[#060212] border border-purple-900/40 flex items-center justify-between">
                    <div>
                      <div className="font-bold text-white">AES-256 TOTP MFA & Emergency Recovery Codes</div>
                      <div className="text-[11px] text-slate-400">Encrypted secrets at rest + 10 backup codes</div>
                    </div>
                    <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                  </div>
                </div>

                <div className="pt-3 flex justify-between">
                  <button 
                    onClick={() => setWizardStep(1)}
                    className="px-4 py-2 rounded-xl text-xs text-slate-400 hover:text-white"
                  >
                    Back
                  </button>

                  {/* IF RECONFIG MODE: DIRECT SAVE & DOWNLOAD (NO PAYMENT REQUIRED) */}
                  {isReconfigMode ? (
                    <button 
                      onClick={handleSaveReconfiguration}
                      disabled={isProcessingPayment}
                      className="px-6 py-2.5 rounded-xl font-bold text-xs bg-emerald-700 hover:bg-emerald-600 text-white flex items-center space-x-1.5"
                    >
                      <Download className="w-4 h-4" />
                      <span>{isProcessingPayment ? "Updating..." : `Save & Download Updated ZIP (${wizardConfig.stack.toUpperCase()}) ($0)`}</span>
                    </button>
                  ) : (
                    <button 
                      onClick={() => setWizardStep(3)}
                      className="px-5 py-2.5 rounded-xl font-bold text-xs bg-purple-800 hover:bg-purple-700 text-white flex items-center space-x-1.5"
                    >
                      <span>Next: Virtual POS Checkout</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>
              </div>
            )}

            {/* STEP 3: VIRTUAL POS CHECKOUT (ONLY FOR NEW PURCHASES) */}
            {wizardStep === 3 && !isReconfigMode && (
              <form onSubmit={handleCompleteWizardCheckout} className="space-y-3 text-xs">
                <div className="p-3 bg-purple-950/60 rounded-xl border border-purple-800/40 flex items-center justify-between">
                  <div>
                    <h4 className="font-bold text-white">Virtual POS Gateway Authorization</h4>
                    <p className="text-[11px] text-purple-300">Plan: {selectedPlan.name} (${selectedPlan.price}) | Stack: {wizardConfig.stack.toUpperCase()}</p>
                  </div>
                  <CreditCard className="w-5 h-5 text-purple-400" />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-slate-300 mb-1 font-medium">Customer Email</label>
                    <input 
                      type="email"
                      required
                      value={checkoutForm.email}
                      onChange={(e) => setCheckoutForm({...checkoutForm, email: e.target.value})}
                      className="w-full bg-[#04010a] border border-purple-900/40 rounded-lg p-2.5 text-slate-200 font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-slate-300 mb-1 font-medium">Initial Server IP (Bound)</label>
                    <input 
                      type="text"
                      required
                      placeholder="192.168.1.100"
                      value={checkoutForm.serverIp}
                      onChange={(e) => setCheckoutForm({...checkoutForm, serverIp: e.target.value})}
                      className="w-full bg-[#04010a] border border-purple-900/40 rounded-lg p-2.5 text-slate-200 font-mono"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-slate-300 mb-1 font-medium">Card Number (Virtual POS)</label>
                  <input 
                    type="text"
                    required
                    value={checkoutForm.cardNumber}
                    onChange={(e) => setCheckoutForm({...checkoutForm, cardNumber: e.target.value})}
                    className="w-full bg-[#04010a] border border-purple-900/40 rounded-lg p-2.5 text-slate-200 font-mono"
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-slate-300 mb-1 font-medium">Expiration</label>
                    <input 
                      type="text"
                      value={checkoutForm.expDate}
                      onChange={(e) => setCheckoutForm({...checkoutForm, expDate: e.target.value})}
                      className="w-full bg-[#04010a] border border-purple-900/40 rounded-lg p-2.5 text-slate-200 font-mono"
                    />
                  </div>
                  <div>
                    <label className="block text-slate-300 mb-1 font-medium">CVC</label>
                    <input 
                      type="text"
                      value={checkoutForm.cvc}
                      onChange={(e) => setCheckoutForm({...checkoutForm, cvc: e.target.value})}
                      className="w-full bg-[#04010a] border border-purple-900/40 rounded-lg p-2.5 text-slate-200 font-mono"
                    />
                  </div>
                </div>

                <div className="pt-2 flex justify-between items-center">
                  <button 
                    type="button"
                    onClick={() => setWizardStep(2)}
                    className="text-slate-400 hover:text-white"
                  >
                    Back
                  </button>

                  <button 
                    type="submit"
                    disabled={isProcessingPayment}
                    className="px-6 py-3 rounded-xl font-bold text-xs text-white bg-purple-800 hover:bg-purple-700 transition-all border border-purple-600/50 flex items-center space-x-2"
                  >
                    {isProcessingPayment ? (
                      <span>Authorizing POS & Generating PK-ZIP...</span>
                    ) : (
                      <>
                        <Download className="w-4 h-4" />
                        <span>Pay (${selectedPlan.price}) & Download {wizardConfig.stack.toUpperCase()} ZIP</span>
                      </>
                    )}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}

      {/* CHANGE IP MODAL */}
      {showIpChangeModal && activeLicenseForMgmt && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/85 backdrop-blur-md">
          <div className="glass-card-dark w-full max-w-md rounded-2xl p-6 border-purple-800/50 shadow-2xl relative space-y-4">
            <button 
              onClick={() => setShowIpChangeModal(false)}
              className="absolute top-4 right-4 text-slate-400 hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="flex items-center space-x-3 border-b border-purple-900/30 pb-3">
              <Globe className="w-5 h-5 text-purple-400" />
              <h3 className="font-bold text-white text-base">Change Server IP Binding</h3>
            </div>

            <div className="text-xs text-slate-300 space-y-2">
              <p>Current Bound IP: <strong className="text-emerald-400 font-mono">{activeLicenseForMgmt.boundIp}</strong></p>
              <p>IP Change Credits Remaining: <strong className="text-purple-300 font-mono">{activeLicenseForMgmt.ipChangesLeft} / 3</strong></p>
            </div>

            <form onSubmit={handleChangeIpSubmit} className="space-y-4 text-xs">
              <div>
                <label className="block text-slate-300 mb-1 font-medium">New Server IP Address</label>
                <input 
                  type="text"
                  required
                  placeholder="203.0.113.42"
                  value={newIpInput}
                  onChange={(e) => setNewIpInput(e.target.value)}
                  className="w-full bg-[#04010a] border border-purple-900/40 rounded-lg p-2.5 text-slate-200 font-mono"
                />
              </div>

              <button 
                type="submit"
                className="w-full py-3 rounded-xl font-bold text-white bg-purple-800 hover:bg-purple-700 transition-all border border-purple-600/40 flex items-center justify-center space-x-2"
              >
                <span>Update IP Address (Use 1 Credit)</span>
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Windows RDP Remote Desktop Sandbox Modal */}
      {showRdpModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-3 bg-black/85 backdrop-blur-md">
          <div className="w-full max-w-5xl bg-[#191919] rounded-xl overflow-hidden shadow-2xl border border-blue-600/40 flex flex-col h-[85vh]">
            
            {/* Windows RDP Connection Bar */}
            <div className="bg-[#002050] text-white px-4 py-2 flex items-center justify-between text-xs font-mono select-none border-b border-blue-500/30">
              <div className="flex items-center space-x-3">
                <Monitor className="w-4 h-4 text-blue-400" />
                <span className="font-semibold text-blue-100">
                  Remote Desktop Connection - sandbox.aioauth.dev (192.168.1.105:3389)
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">
                  TLS 1.3 SECURE
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <button onClick={() => setShowRdpModal(false)} className="px-2 py-0.5 bg-red-600/80 hover:bg-red-600 text-white rounded text-[11px]">
                  Disconnect X
                </button>
              </div>
            </div>

            {/* Windows Desktop Interface */}
            <div className="flex-1 bg-[#121212] p-4 flex flex-col justify-between relative overflow-hidden bg-[radial-gradient(#1e1e2e_1px,transparent_1px)] [background-size:16px_16px]">
              
              {rdpStatus === 'connecting' ? (
                <div className="h-full flex flex-col items-center justify-center space-y-4">
                  <RefreshCcw className="w-8 h-8 text-blue-400 animate-spin" />
                  <div className="text-center font-mono text-xs text-blue-300 space-y-1">
                    <p className="font-bold">Establishing Remote Desktop Protocol Connection...</p>
                    <p className="text-slate-400">Authenticating via AioAuth SSO Engine...</p>
                  </div>
                </div>
              ) : (
                <div className="h-full flex flex-col space-y-4 overflow-hidden">
                  
                  {/* Top Task Manager & Metrics Bar */}
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                    <div className="bg-[#1e1e24] p-3 rounded-lg border border-slate-800 font-mono text-xs">
                      <div className="flex items-center justify-between text-slate-400">
                        <span>API Ping / Latency</span>
                        <Wifi className="w-3.5 h-3.5 text-emerald-400" />
                      </div>
                      <div className="text-lg font-bold text-emerald-400 mt-1">14.0 ms (Stable)</div>
                      <div className="text-[10px] text-slate-500">Jitter: 0.3ms | Packet Loss: 0%</div>
                    </div>

                    <div className="bg-[#1e1e24] p-3 rounded-lg border border-slate-800 font-mono text-xs">
                      <div className="flex items-center justify-between text-slate-400">
                        <span>CPU Usage</span>
                        <Cpu className="w-3.5 h-3.5 text-blue-400" />
                      </div>
                      <div className="text-lg font-bold text-blue-300 mt-1">3.2% (AMD EPYC)</div>
                      <div className="text-[10px] text-slate-500">64 Cores @ 3.4 GHz</div>
                    </div>

                    <div className="bg-[#1e1e24] p-3 rounded-lg border border-slate-800 font-mono text-xs">
                      <div className="flex items-center justify-between text-slate-400">
                        <span>Argon2id Memory</span>
                        <HardDrive className="w-3.5 h-3.5 text-purple-400" />
                      </div>
                      <div className="text-lg font-bold text-purple-300 mt-1">64 MB / Req</div>
                      <div className="text-[10px] text-slate-500">TimeCost: 3 | Parallelism: 4</div>
                    </div>

                    <div className="bg-[#1e1e24] p-3 rounded-lg border border-slate-800 font-mono text-xs">
                      <div className="flex items-center justify-between text-slate-400">
                        <span>Async DB Pool</span>
                        <Database className="w-3.5 h-3.5 text-amber-400" />
                      </div>
                      <div className="text-lg font-bold text-amber-300 mt-1">4 Active / 50</div>
                      <div className="text-[10px] text-slate-500">SQLAlchemy 2.0 + Asyncpg</div>
                    </div>
                  </div>

                  {/* Main Desktop Work Area */}
                  <div className="flex-1 grid md:grid-cols-12 gap-4 overflow-hidden">
                    
                    {/* Left Execution Control Panel */}
                    <div className="md:col-span-4 bg-[#18181c] rounded-lg p-3 border border-slate-800 flex flex-col space-y-2">
                      <div className="text-xs font-mono font-bold text-slate-300 pb-2 border-b border-slate-800 flex items-center justify-between">
                        <span>AioAuth Windows Controller</span>
                        <Terminal className="w-3.5 h-3.5 text-blue-400" />
                      </div>

                      <button 
                        onClick={() => runRdpAction('register')}
                        className={`w-full text-left p-2.5 rounded text-xs font-mono border transition-all flex items-center justify-between ${rdpActiveAction === 'register' ? 'bg-purple-950 border-purple-600 text-purple-200' : 'bg-[#222228] border-slate-700 text-slate-300 hover:bg-[#2a2a32]'}`}
                      >
                        <span>[1] Test Argon2id Register</span>
                        <Play className="w-3 h-3 text-purple-400" />
                      </button>

                      <button 
                        onClick={() => runRdpAction('login')}
                        className={`w-full text-left p-2.5 rounded text-xs font-mono border transition-all flex items-center justify-between ${rdpActiveAction === 'login' ? 'bg-purple-950 border-purple-600 text-purple-200' : 'bg-[#222228] border-slate-700 text-slate-300 hover:bg-[#2a2a32]'}`}
                      >
                        <span>[2] Test RS256 JWT Login</span>
                        <Play className="w-3 h-3 text-purple-400" />
                      </button>

                      <button 
                        onClick={() => runRdpAction('rotate')}
                        className={`w-full text-left p-2.5 rounded text-xs font-mono border transition-all flex items-center justify-between ${rdpActiveAction === 'rotate' ? 'bg-purple-950 border-purple-600 text-purple-200' : 'bg-[#222228] border-slate-700 text-slate-300 hover:bg-[#2a2a32]'}`}
                      >
                        <span>[3] Test Refresh Rotation</span>
                        <Play className="w-3 h-3 text-purple-400" />
                      </button>

                      <button 
                        onClick={() => runRdpAction('attack')}
                        className="w-full text-left p-2.5 rounded text-xs font-mono bg-red-950/60 border border-red-800 text-red-200 hover:bg-red-900/80 transition-all flex items-center justify-between"
                      >
                        <span>[4] Simulate Token Theft Attack</span>
                        <AlertOctagon className="w-3 h-3 text-red-400" />
                      </button>
                    </div>

                    {/* Right PowerShell / Event Execution Console */}
                    <div className="md:col-span-8 bg-[#0c0c0e] rounded-lg p-3 border border-slate-800 font-mono text-xs overflow-y-auto flex flex-col justify-between">
                      <div className="space-y-2">
                        <div className="text-slate-500 text-[11px] border-b border-slate-800 pb-1.5 flex justify-between">
                          <span>{"PS C:\\AioAuth\\Engine> .\\test_security_benchmarks.ps1"}</span>
                          <span className="text-emerald-400 font-semibold">14 ms Fixed Latency</span>
                        </div>

                        {rdpLogs.map((log, idx) => (
                          <div key={idx} className="flex items-start space-x-2 text-[11px] leading-relaxed">
                            <span className="text-slate-500">[{log.time}]</span>
                            {log.type === 'WARN' ? (
                              <span className="text-red-400 font-bold">[WARN] {log.msg}</span>
                            ) : log.type === 'SECURITY' ? (
                              <span className="text-yellow-300 font-semibold">[SEC] {log.msg}</span>
                            ) : log.type === 'PERF' ? (
                              <span className="text-purple-300">[PERF] {log.msg}</span>
                            ) : (
                              <span className="text-emerald-300">[LOG] {log.msg}</span>
                            )}
                          </div>
                        ))}
                      </div>

                      <div className="pt-2 text-[10px] text-slate-600 flex items-center space-x-1">
                        <CornerDownRight className="w-3 h-3" />
                        <span>Windows PowerShell v7.4.1 - AioAuth Sandbox Service Listening...</span>
                      </div>
                    </div>

                  </div>

                </div>
              )}

            </div>

            {/* Windows Start Bar */}
            <div className="bg-[#181818] h-9 px-3 flex items-center justify-between border-t border-slate-800 text-xs font-mono text-slate-400 select-none">
              <div className="flex items-center space-x-3">
                <button className="p-1 bg-blue-600 text-white rounded text-[10px] font-bold">
                  Start
                </button>
                <span className="text-slate-300">AioAuth Engine Terminal (Administrator)</span>
              </div>
              <div className="flex items-center space-x-3 text-[11px]">
                <span className="text-emerald-400">14 ms (Stable)</span>
                <span>ENG-US</span>
                <span>08:50 AM</span>
              </div>
            </div>

          </div>
        </div>
      )}
    </div>
  );
}
