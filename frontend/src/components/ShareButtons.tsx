import { useState } from 'react';
import { Share2, Twitter, Linkedin, Copy, Check } from 'lucide-react';
import { apiService } from '../services/api';

interface ShareButtonsProps {
  username: string;
  score: number;
}

export default function ShareButtons({ username, score }: ShareButtonsProps) {
  const [copied, setCopied] = useState(false);
  const [shareUrl, setShareUrl] = useState<string | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);

  const generateShareUrl = async () => {
    if (shareUrl) return shareUrl;

    setIsGenerating(true);
    try {
      const response = await apiService.createShareableReport(username);
      const fullUrl = `${window.location.origin}${response.share_url}`;
      setShareUrl(fullUrl);
      return fullUrl;
    } catch (error) {
      console.error('Error generating share URL:', error);
      return window.location.href;
    } finally {
      setIsGenerating(false);
    }
  };

  const handleCopyLink = async () => {
    const url = await generateShareUrl();
    await navigator.clipboard.writeText(url);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleTwitterShare = async () => {
    const url = await generateShareUrl();
    const text = `I scored ${score}/100 on GitHub Portfolio Analyzer! Check out my hirability score: ${url}`;
    window.open(
      `https://twitter.com/intent/tweet?text=${encodeURIComponent(text)}`,
      '_blank'
    );
  };

  const handleLinkedInShare = async () => {
    const url = await generateShareUrl();
    window.open(
      `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}`,
      '_blank'
    );
  };

  return (
    <div className="bg-white rounded-xl shadow-md border border-gray-200 p-6">
      <div className="flex items-center space-x-2 mb-4">
        <Share2 className="w-5 h-5 text-gray-700" />
        <h3 className="text-lg font-bold text-gray-900">Share Your Score</h3>
      </div>

      <p className="text-sm text-gray-600 mb-4">
        Share your GitHub profile analysis with others!
      </p>

      <div className="flex flex-wrap gap-3">
        <button
          onClick={handleCopyLink}
          disabled={isGenerating}
          className="flex items-center space-x-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition disabled:opacity-50"
        >
          {copied ? (
            <>
              <Check className="w-4 h-4" />
              <span>Copied!</span>
            </>
          ) : (
            <>
              <Copy className="w-4 h-4" />
              <span>Copy Link</span>
            </>
          )}
        </button>

        <button
          onClick={handleTwitterShare}
          disabled={isGenerating}
          className="flex items-center space-x-2 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg transition disabled:opacity-50"
        >
          <Twitter className="w-4 h-4" />
          <span>Twitter</span>
        </button>

        <button
          onClick={handleLinkedInShare}
          disabled={isGenerating}
          className="flex items-center space-x-2 px-4 py-2 bg-blue-700 hover:bg-blue-800 text-white rounded-lg transition disabled:opacity-50"
        >
          <Linkedin className="w-4 h-4" />
          <span>LinkedIn</span>
        </button>
      </div>
    </div>
  );
}

