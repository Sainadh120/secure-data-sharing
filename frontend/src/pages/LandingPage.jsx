import React from 'react';
import { motion } from "framer-motion";
// Import new icons for the updated hero section
import { ShieldCheck, Database, Share2, Mail, Phone, MapPin, FileLock, Users, Cpu } from "lucide-react";
import AuthModal from "../components/AuthModal";

export default function LandingPage({ authOpen, setAuthOpen, onLoginSuccess }) {

  // Data for the hero section's key points
  const heroFeatures = [
    { icon: <FileLock className="w-6 h-6 text-cyan-400" />, text: "End-to-End Encrypted Storage" },
    { icon: <Users className="w-6 h-6 text-cyan-400" />, text: "Secure Team Collaboration" },
    { icon: <Cpu className="w-6 h-6 text-cyan-400" />, text: "Private Machine Learning" },
  ];

  // Data for the "About" section
  const aboutFeatures = [
    { icon: <ShieldCheck className="w-8 h-8 text-cyan-400" />, title: "Zero-Knowledge Security", description: "Every file is encrypted on your device before being uploaded, ensuring complete privacy." },
    { icon: <Share2 className="w-8 h-8 text-cyan-400" />, title: "Secure Collaboration", description: "Share files and data with granular permissions and full audit trails for teams and individuals." },
    { icon: <Database className="w-8 h-8 text-cyan-400" />, title: "Database Protection", description: "Mirai acts as a cryptographic layer for your databases, protecting sensitive data at its source." },
  ];
  
  // Data for the "Contact" section
  const contactDetails = [
      { icon: <Mail className="w-7 h-7 text-purple-400"/>, title: "General Inquiries", detail: "contact@mirai.security", href: "mailto:contact@mirai.security" },
      { icon: <Phone className="w-7 h-7 text-purple-400"/>, title: "Sales & Support", detail: "+1 (555) 123-4567", href: "tel:+15551234567" },
      { icon: <MapPin className="w-7 h-7 text-purple-400"/>, title: "Main Office", detail: "123 Innovation Drive, Tech City, USA", href: "#" },
  ];

  const scrollToSection = (id) => {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
  };

  return (
    <div className="bg-gray-900 text-white font-sans">
      {/* ======================= Hero Section ======================= */}
      <section className="pt-32 pb-20 text-center bg-gray-900">
        <div className="max-w-4xl mx-auto px-4">
          <motion.h1 
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7 }}
            className="text-4xl md:text-6xl font-extrabold tracking-tight text-white"
          >
            The Unified Platform for <span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">Secure Data</span>
          </motion.h1>
          
          {/* --- UPDATED, MORE STRUCTURED TEXT --- */}
          <motion.p 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2, duration: 0.7 }}
            className="mt-6 max-w-2xl mx-auto text-lg text-gray-400"
          >
            Mirai is a comprehensive security platform designed for the modern data-driven world. Our mission is to deliver enterprise-grade security with the simplicity that empowers every user to take control of their digital privacy.
          </motion.p>

          {/* New visual breakdown of key features */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.7 }}
            className="mt-8 flex flex-col sm:flex-row justify-center items-center gap-6 sm:gap-12"
          >
            {heroFeatures.map(feature => (
              <div key={feature.text} className="flex items-center gap-3">
                {feature.icon}
                <span className="text-gray-300">{feature.text}</span>
              </div>
            ))}
          </motion.div>

          <motion.div 
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.4, duration: 0.5 }}
            className="mt-12 flex justify-center gap-4"
          >
            <button onClick={() => setAuthOpen(true)} className="px-8 py-3 font-semibold text-white bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg shadow-md hover:opacity-90 transition">
              Get Started Free
            </button>
            <button onClick={() => scrollToSection('about')} className="px-8 py-3 font-semibold text-white bg-gray-700 border border-gray-600 rounded-lg shadow-sm hover:bg-gray-600 transition">
              Learn More
            </button>
          </motion.div>
        </div>
      </section>

      {/* ======================= About Section ======================= */}
      <section id="about" className="py-24 bg-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center">
                <h2 className="text-3xl font-extrabold text-white">Everything you need. Nothing you don't.</h2>
                <p className="mt-4 max-w-2xl mx-auto text-lg text-gray-400">
                    A single platform to secure your entire data lifecycle.
                </p>
            </div>
            <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-10">
                {aboutFeatures.map(feature => (
                    <motion.div 
                        key={feature.title} 
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5 }}
                        viewport={{ once: true }}
                        className="text-center p-6 bg-gray-900 rounded-xl border border-gray-700"
                    >
                        <div className="flex items-center justify-center h-12 w-12 rounded-lg bg-gray-800 mx-auto">{feature.icon}</div>
                        <h3 className="mt-5 text-lg font-medium text-white">{feature.title}</h3>
                        <p className="mt-2 text-base text-gray-400">{feature.description}</p>
                    </motion.div>
                ))}
            </div>
        </div>
      </section>
      
      {/* ======================= Contact Section ======================= */}
      <section id="contact" className="py-24 bg-gray-900">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <h2 className="text-3xl font-extrabold text-white">Contact Our Team</h2>
            <p className="mt-4 max-w-2xl mx-auto text-lg text-gray-400">
                Have a question or need support? We're here to help you get started.
            </p>
            <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8">
                {contactDetails.map(item => (
                     <motion.a 
                        key={item.title}
                        href={item.href}
                        initial={{ opacity: 0, y: 20 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5 }}
                        viewport={{ once: true }}
                        className="p-8 bg-gray-800 rounded-2xl hover:bg-gray-700 transition-colors border border-gray-700"
                    >
                        {item.icon}
                        <h3 className="mt-4 text-xl font-bold text-white">{item.title}</h3>
                        <p className="mt-2 text-gray-400">{item.detail}</p>
                    </motion.a>
                ))}
            </div>
          </div>
      </section>

      {/* ======================= Footer ======================= */}
      <footer className="bg-gray-900 border-t border-gray-800">
        <div className="max-w-7xl mx-auto py-12 px-4 sm:px-6 lg:px-8">
            <p className="text-base text-gray-500 text-center">&copy; {new Date().getFullYear()} Mirai Security, Inc. All rights reserved.</p>
        </div>
      </footer>

      <AuthModal
        open={authOpen}
        onClose={() => setAuthOpen(false)}
        onLoginSuccess={onLoginSuccess}
      />
    </div>
  );
}

