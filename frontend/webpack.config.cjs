const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');
const webpack = require('webpack');

module.exports = (env, argv) => {
  const isProduction = argv.mode === 'production';

  return {
    experiments: {
      topLevelAwait: true,
    },
    entry: './src/webpack-entry.mjs',
    output: {
      path: path.resolve(__dirname, 'webpack-dist'),
      filename: isProduction ? '[name].[contenthash].js' : '[name].js',
      clean: true,
      environment: {
        module: true,
        arrowFunction: true,
        bigIntLiteral: false,
        const: true,
        destructuring: true,
        dynamicImport: false,
        forOf: true,
      },
    },
    watch: !isProduction,
    watchOptions: {
      ignored: /node_modules/,
      poll: 1000,
      aggregateTimeout: 300,
    },
    resolve: {
      extensions: ['.js', '.ts', '.svelte'],
      fallback: {
        "svelte/internal": false,
        "svelte/internal/disclose-version": false,
      },
    },
    module: {
      rules: [
        {
          test: /\.svelte$/,
          use: {
            loader: 'svelte-loader',
            options: {
              compilerOptions: {
                dev: !isProduction,
                css: 'injected',
                generate: 'dom',
              },
              emitCss: isProduction,
              hotReload: false,
              handleHotUpdate: () => false,
              onwarn: (warning, handler) => {
                // Ignore accessibility warnings and unused CSS warnings
                if (warning.code.startsWith('a11y-') || warning.code === 'css-unused-selector') {
                  return;
                }
                handler(warning);
              },
              preprocess: require('svelte-preprocess')({
                pug: true,
                scss: true,
                postcss: {
                  plugins: [
                    require('tailwindcss'),
                    require('autoprefixer'),
                  ],
                },
              }),
            },
          },
        },
        {
          test: /\.css$/,
          use: ['style-loader', 'css-loader', 'postcss-loader'],
        },
        {
          test: /\.scss$/,
          use: [
            'style-loader',
            'css-loader',
            'postcss-loader',
            'sass-loader',
          ],
        },
        {
          test: /\.sass$/,
          use: [
            'style-loader',
            'css-loader',
            'postcss-loader',
            {
              loader: 'sass-loader',
              options: {
                sassOptions: {
                  indentedSyntax: true,
                },
              },
            },
          ],
        },
        {
          test: /\.pug$/,
          use: 'pug-loader',
        },
        {
          test: /\.ts$/,
          use: 'ts-loader',
          exclude: /node_modules/,
        },
      ],
    },
    plugins: [
      new HtmlWebpackPlugin({
        template: './src/webpack-index.html',
        title: 'Svelte + Django Webpack App',
        inject: false,
      }),
      new webpack.DefinePlugin({
        'import.meta.url': 'JSON.stringify(window.location.href)',
        'import.meta.env': '{}',
      }),
    ],
    devServer: {
      static: {
        directory: path.join(__dirname, 'webpack-dist'),
      },
      hot: false,
      port: 5174,
      host: '0.0.0.0',
      historyApiFallback: true,
      open: false,
      liveReload: true,
      watchFiles: ['src/**/*'],
      devMiddleware: {
        writeToDisk: true,
      },
    },
    devtool: isProduction ? false : 'source-map',
    optimization: {
      minimize: isProduction,
      splitChunks: false,
      usedExports: false,
    },
    stats: {
      errorDetails: true,
    },
  };
};
