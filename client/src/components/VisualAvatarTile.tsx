import { useEffect, useState } from 'react';
import { Crown, Mic, MicOff, Sparkles, Volume2 } from 'lucide-react';
import type { VisualGDPersona } from '../api/visualGd';

interface VisualAvatarTileProps {
  persona: VisualGDPersona;
  isSpeaking: boolean;
  isMuted?: boolean;
  speechLevel?: number; // 0..1 live voice/syllable energy
  speakingSeconds?: number;
  lastIntent?: string;
  compact?: boolean;
}

const INTENT_LABEL: Record<string, string> = {
  intro: 'Opening',
  agree: 'Agrees',
  disagree: 'Challenges',
  followup: 'Follow-up',
  counter: 'Counterpoint',
  prompt: 'Inviting You',
  synthesis: 'Synthesizing',
  contribution: 'Sharing',
};

export default function VisualAvatarTile({
  persona,
  isSpeaking,
  isMuted = false,
  speechLevel = 0,
  speakingSeconds = 0,
  lastIntent,
  compact = false,
}: VisualAvatarTileProps) {
  const [blink, setBlink] = useState(false);
  const [headPose, setHeadPose] = useState({ rx: 0, ry: 0, ty: 0 });
  const [imgError, setImgError] = useState(false);

  // Periodic natural blink animation every 3–5.5s
  useEffect(() => {
    let timer: number;
    const scheduleBlink = () => {
      const delay = 2800 + Math.random() * 2800;
      timer = window.setTimeout(() => {
        setBlink(true);
        window.setTimeout(() => {
          setBlink(false);
          scheduleBlink();
        }, 145);
      }, delay);
    };
    scheduleBlink();
    return () => window.clearTimeout(timer);
  }, []);

  // Natural subtle 3D head movement: gentle breathing idle, livelier nods when speaking
  useEffect(() => {
    const start = Date.now() + persona.name.length * 370;
    const id = window.setInterval(() => {
      const t = (Date.now() - start) / 1000;
      if (isSpeaking) {
        setHeadPose({
          rx: Math.sin(t * 3.1) * 2.1 + Math.cos(t * 5.2) * 0.9,
          ry: Math.sin(t * 2.0) * 2.6,
          ty: Math.sin(t * 4.4) * -1.8,
        });
      } else {
        setHeadPose({
          rx: Math.sin(t * 0.65) * 0.9,
          ry: Math.cos(t * 0.45) * 1.15,
          ty: Math.sin(t * 0.9) * -0.9,
        });
      }
    }, 90);
    return () => window.clearInterval(id);
  }, [isSpeaking, persona.name.length]);

  const energy = isSpeaking ? Math.max(0.28, Math.min(1, speechLevel || 0.55)) : 0;
  const lipScaleY = isSpeaking ? 0.45 + energy * 1.15 : 0;
  const lipOpacity = isSpeaking ? 0.34 + energy * 0.42 : 0;

  const initials = persona.name
    .split(' ')
    .filter((p) => !p.endsWith('.'))
    .map((p) => p[0])
    .join('')
    .slice(0, 2);

  return (
    <div
      className={`vgd-video-tile ${isSpeaking ? 'speaking' : ''} ${compact ? 'compact' : ''}`}
      style={{ '--vgd-accent': persona.accent_color } as React.CSSProperties}
    >
      {/* 3D Perspective Stage */}
      <div className="vgd-avatar-stage">
        <div
          className="vgd-avatar-motion"
          style={{
            transform: `perspective(720px) rotateX(${headPose.rx}deg) rotateY(${headPose.ry}deg) translate3d(0, ${headPose.ty}px, 0) scale(${isSpeaking ? 1.045 : 1.02})`,
          }}
        >
          {!imgError ? (
            <img
              src={persona.avatar_url}
              alt={persona.name}
              className="vgd-avatar-img"
              onError={() => setImgError(true)}
              draggable={false}
            />
          ) : (
            <div className="vgd-avatar-fallback" style={{ background: persona.accent_color }}>
              {initials}
            </div>
          )}

          {/* Subtle ambient lighting sheen reacting to speech */}
          <div
            className="vgd-avatar-sheen"
            style={{ opacity: isSpeaking ? 0.16 + energy * 0.14 : 0.04 }}
          />

          {/* Subtle realistic eyelid blink shimmer */}
          {blink && <div className="vgd-avatar-blink" />}

          {/* Real-time Lip-Sync Articulation Overlay aligned to lower-center mouth region */}
          {isSpeaking && (
            <div
              className="vgd-lipsync-overlay"
              style={{
                opacity: lipOpacity,
                transform: `translate(-50%, -50%) scaleY(${lipScaleY}) scaleX(${0.92 + energy * 0.18})`,
              }}
            />
          )}
        </div>
      </div>

      {/* Bottom dark vignette for crisp name contrast */}
      <div className="vgd-tile-scrim" />

      {/* Top Left Role / Intent Badge */}
      <div className="vgd-tile-top-left">
        {persona.role === 'moderator' ? (
          <span className="vgd-pill vgd-pill-mod">
            <Crown size={11} /> Moderator
          </span>
        ) : (
          <span className="vgd-pill">
            <Sparkles size={11} /> {persona.title}
          </span>
        )}
        {isSpeaking && lastIntent && (
          <span className="vgd-pill vgd-pill-live">
            {INTENT_LABEL[lastIntent] || 'Speaking'}
          </span>
        )}
      </div>

      {/* Top Right Audio / Equalizer Indicator */}
      <div className="vgd-tile-top-right">
        {isSpeaking ? (
          <div className="vgd-eq-badge" aria-label="Speaking">
            <span style={{ height: `${6 + energy * 10}px` }} />
            <span style={{ height: `${10 + energy * 8}px` }} />
            <span style={{ height: `${5 + energy * 11}px` }} />
          </div>
        ) : isMuted ? (
          <span className="vgd-mic-dot muted">
            <MicOff size={12} />
          </span>
        ) : (
          <span className="vgd-mic-dot">
            <Mic size={12} />
          </span>
        )}
      </div>

      {/* Bottom Info Bar */}
      <div className="vgd-tile-bottom">
        <div className="vgd-tile-name-row">
          {isSpeaking && <Volume2 size={13} color={persona.accent_color} />}
          <span className="vgd-tile-name">{persona.name}</span>
        </div>
        {speakingSeconds > 0 && (
          <span className="vgd-tile-time">{Math.round(speakingSeconds)}s</span>
        )}
      </div>
    </div>
  );
}
