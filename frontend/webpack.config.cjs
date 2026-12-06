const path = require('node:path')
const webpack = require('webpack')
const HtmlWebpackPlugin = require('html-webpack-plugin')

module.exports = {
  entry: './src/main.jsx',
  output: { path: path.resolve(__dirname, 'dist'), publicPath: '/', clean: true },
  resolve: { extensions: ['.jsx', '.js', '.json'] },
  module: { rules: [
    { test: /\.jsx$/, exclude: /node_modules/, use: {loader: 'babel-loader', options: {
      presets: [['@babel/preset-react', {runtime:'automatic'}]],
    }}},
    {test: /\.css$/, use:['style-loader', 'css-loader']},
  ]},
  plugins: [
    new HtmlWebpackPlugin({template:'./index.webpack.html', favicon:'./public/favicon.svg'}),
    new webpack.DefinePlugin({
      'import.meta.env.VITE_API_URL': JSON.stringify(process.env.VITE_API_URL || ''),
      'import.meta.env.VITE_PUBLIC_DEMO': JSON.stringify(process.env.VITE_PUBLIC_DEMO || ''),
    }),
  ],
  devServer: {host:'127.0.0.1', port:Number(process.env.FRAUDGUARD_FRONTEND_PORT || 5173), historyApiFallback:true},
}
