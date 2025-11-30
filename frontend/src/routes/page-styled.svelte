<script>
  import './styles/main.scss';
  
  let message = '';
  let loading = false;
  let email = '';
  let subscribed = false;

  async function fetchMessage() {
    loading = true;
    try {
      const response = await fetch('http://localhost:8000/api/hello/');
      const data = await response.json();
      message = data.message;
    } catch (error) {
      message = 'Error connecting to backend: ' + error.message;
    } finally {
      loading = false;
    }
  }

  function handleSubscribe() {
    if (email) {
      subscribed = true;
      setTimeout(() => {
        subscribed = false;
        email = '';
      }, 3000);
    }
  }

  fetchMessage();
</script>

template(lang="pug")
  .min-h-screen.bg-gradient-to-br.from-blue-50.to-indigo-100
    header(class="header")
      .container.mx-auto.px-4.py-6
        .flex.items-center.justify-between
          h1(class="header__title") Svelte + Django + Tailwind
          nav(class="header__nav")
            ul
              li
                a(href="#features") Features
              li
                a(href="#demo") Demo
              li
                a(href="#contact") Contact

    main.container.mx-auto.px-4.py-8
      .text-center.mb-12
        h2.text-4xl.font-bold.text-gray-800.mb-4
          | Modern Web Development Stack
        p.text-xl.text-gray-600.max-w-3xl.mx-auto
          | Experience the power of Svelte, Tailwind CSS, Sass, and Django in a unified Docker environment

      #demo.grid.md:grid-cols-2.gap-8.mb-12
        .card
          h3.text-2xl.font-semibold.text-primary-600.mb-4 Backend API Test
          p.text-gray-600.mb-6 Test the connection between frontend and backend
          
          .bg-gray-50.rounded-lg.p-4.mb-6
            if loading
              .flex.items-center
                .animate-spin.rounded-full.h-4.w-4.border-b-2.border-primary-600.mr-2
                | Loading message from backend...
            else if message
              p.text-sm.font-mono.bg-gray-800.text-green-400.p-3.rounded
                | {message}
            else
              p.text-gray-500 No message received
              
          button.btn.btn-primary(@click={fetchMessage})
            | Refresh Message

        .card
          h3.text-2xl.font-semibold.text-primary-600.mb-4 Newsletter Signup
          p.text-gray-600.mb-6 Subscribe to get updates on modern web development
          
          form(@submit|preventDefault={handleSubscribe})
            .mb-4
              label.block.text-sm.font-medium.text-gray-700.mb-2(for="email")
                | Email Address
              input#email.input-field(type="email" placeholder="your@email.com" bind:value={email} required)
            
            if subscribed
              .bg-green-100.border.border-green-400.text-green-700.px-4.py-3.rounded.mb-4
                | ✅ Successfully subscribed!
            else
              button.btn.btn-primary.w-full(type="submit" disabled={!email})
                | Subscribe

      #features
        h2.text-3xl.font-bold.text-center.text-gray-800.mb-8 Technology Features
        .grid.md:grid-cols-3.gap-6
          .card.text-center
            .text-4xl.mb-4 ⚡
            h3.text-xl.font-semibold.text-primary-600.mb-2 Tailwind CSS
            p.text-gray-600 Utility-first CSS framework for rapid UI development
            .mt-4.space-y-2
              .text-sm.text-gray-500 ✅ Responsive design
              .text-sm.text-gray-500 ✅ Custom components
              .text-sm.text-gray-500 ✅ Dark mode ready

          .card.text-center
            .text-4xl.mb-4 🎨
            h3.text-xl.font-semibold.text-primary-600.mb-2 Sass/SCSS
            p.text-gray-600 Powerful CSS preprocessor with advanced features
            .mt-4.space-y-2
              .text-sm.text-gray-500 ✅ Variables & mixins
              .text-sm.text-gray-500 ✅ Nested selectors
              .text-sm.text-gray-500 ✅ Functions & loops

          .card.text-center
            .text-4xl.mb-4 🐳
            h3.text-xl.font-semibold.text-primary-600.mb-2 Docker Ready
            p.text-gray-600 Containerized development with auto-rebuild
            .mt-4.space-y-2
              .text-sm.text-gray-500 ✅ Hot reload
              .text-sm.text-gray-500 ✅ Volume mounts
              .text-sm.text-gray-500 ✅ Cross-platform

      .mt-12.text-center
        .bg-white.rounded-lg.shadow-lg.p-8.max-w-2xl.mx-auto
          h3.text-2xl.font-bold.text-gray-800.mb-4 Build Systems Comparison
          .grid.md:grid-cols-2.gap-6.text-left
            div
              h4.font-semibold.text-primary-600.mb-2 Vite (Port 5173)
              ul.space-y-1.text-sm.text-gray-600
                li ⚡ Lightning fast HMR
                li 📦 Optimized builds
                li 🔧 SvelteKit integration
                li 🎯 Modern ES modules

            div
              h4.font-semibold.text-primary-600.mb-2 Webpack (Port 5174)
              ul.space-y-1.text-sm.text-gray-600
                li 🔧 Extensive plugin ecosystem
                li 🎨 Advanced asset processing
                li 📊 Detailed bundle analysis
                li 🏗️ Enterprise-grade config

    footer.bg-gray-800.text-white.py-8.mt-16
      .container.mx-auto.px-4.text-center
        p.text-gray-400
          | Built with ❤️ using Svelte, Tailwind CSS, Sass, Pug, and Django
        .mt-2.text-sm.text-gray-500
          | Running in Docker with auto-rebuild capabilities
