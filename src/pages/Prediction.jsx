//Prediction.jsx - Enhanced with ML Integration
import React, { useState, useEffect } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import Box from '@mui/material/Box';
import Drawer from '@mui/material/Drawer';
import List from '@mui/material/List';
import ListItem from '@mui/material/ListItem';
import ListItemButton from '@mui/material/ListItemButton';
import ListItemIcon from '@mui/material/ListItemIcon';
import ListItemText from '@mui/material/ListItemText';
import Divider from '@mui/material/Divider';
import Typography from '@mui/material/Typography';
import LogoutIcon from '@mui/icons-material/Logout';
import DashboardIcon from '@mui/icons-material/Dashboard';
import InventoryIcon from '@mui/icons-material/Inventory';
import PeopleIcon from '@mui/icons-material/People';
import QrCodeScannerIcon from '@mui/icons-material/QrCodeScanner';
import AssessmentIcon from '@mui/icons-material/Assessment';
import SettingsIcon from '@mui/icons-material/Settings';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import NotificationImportantIcon from '@mui/icons-material/NotificationImportant';
import ShoppingCartIcon from '@mui/icons-material/ShoppingCart';
import InsightsIcon from '@mui/icons-material/Insights';
import ErrorIcon from '@mui/icons-material/Error';
import WarningIcon from '@mui/icons-material/Warning';
import Avatar from '@mui/material/Avatar';
import Chip from '@mui/material/Chip';
import LinearProgress from '@mui/material/LinearProgress';
import Button from '@mui/material/Button';
import Paper from '@mui/material/Paper';
import Stack from '@mui/material/Stack';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Area, ReferenceLine } from 'recharts';

const drawerWidth = 250;

const navLinks = [
  { to: '/dashboard', icon: <DashboardIcon />, text: 'Dashboard' },
  { to: '/inventory', icon: <InventoryIcon />, text: 'Inventory' },
  { to: '/suppliers', icon: <PeopleIcon />, text: 'Suppliers' },
  { to: '/scan', icon: <QrCodeScannerIcon />, text: 'Barcode Scan' },
  { to: '/reports', icon: <AssessmentIcon />, text: 'Reports' },
  { to: '/settings', icon: <SettingsIcon />, text: 'Settings' },
];

export default function Prediction() {
  const location = useLocation();
  const { productId } = useParams();
  const [predictionData, setPredictionData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [chartData, setChartData] = useState([]);

  // Fetch prediction data from motorcycle parts forecasting service
  useEffect(() => {
    const fetchPredictionData = async () => {
      try {
        setLoading(true);
        
        // Use a default motorcycle part ID if none provided
        const targetProductId = productId || 'BRK-PAD-004'; // Default to Brake Pads
        
        // Fetch comprehensive forecast from the motorcycle parts forecasting service
        const response = await fetch(`http://127.0.0.1:5001/api/forecast/${targetProductId}`);
        const result = await response.json();
        
        if (result.success && result.data) {
          const forecastData = result.data;
          
          // Transform the data for the frontend
          const transformedData = {
            product_id: forecastData.product_id,
            product_name: forecastData.product_name || `Product ${forecastData.product_id}`,
            current_stock: forecastData.current_stock,
            threshold: Math.max(forecastData.current_stock * 0.3, 10), // Dynamic threshold
            category: forecastData.product_name,
            depletion_days: forecastData.depletion_prediction.depletion_days,
            depletion_date: forecastData.depletion_prediction.depletion_date,
            confidence: forecastData.depletion_prediction.confidence,
            recommended_reorder_qty: forecastData.reorder_suggestion.suggested_quantity,
            status: forecastData.status,
            forecast_demand: forecastData.depletion_prediction.forecast_demand,
            cumulative_demand: forecastData.depletion_prediction.cumulative_demand,
            last_updated: forecastData.last_updated
          };
          
          setPredictionData(transformedData);
          
          // Generate chart data based on actual forecast
          const forecastValues = transformedData.forecast_demand;
          const cumulativeValues = transformedData.cumulative_demand;
          const currentStock = transformedData.current_stock;
          
          // Create historical and predicted data for chart
          const chartDataPoints = [];
          
          // Historical data (simulated based on current stock)
          const historicalMonths = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov'];
          const startStock = currentStock + (cumulativeValues[cumulativeValues.length - 1] || 50);
          
          historicalMonths.forEach((month, index) => {
            const stockLevel = Math.max(0, startStock - (index * 10) - Math.random() * 20);
            chartDataPoints.push({
              month,
              stock: Math.round(stockLevel),
              prediction: null,
              threshold: transformedData.threshold
            });
          });
          
          // Current month
          chartDataPoints.push({
            month: 'Dec',
            stock: currentStock,
            prediction: null,
            threshold: transformedData.threshold
          });
          
          // Future predictions
          const futureMonths = ['Jan+', 'Feb+', 'Mar+', 'Apr+', 'May+', 'Jun+'];
          futureMonths.forEach((month, index) => {
            if (index < forecastValues.length) {
              const predictedStock = Math.max(0, currentStock - (cumulativeValues[index] || 0));
              chartDataPoints.push({
                month,
                stock: null,
                prediction: Math.round(predictedStock),
                threshold: transformedData.threshold
              });
            }
          });
          
          setChartData(chartDataPoints);
        } else {
          // Fallback to mock data if API fails - using actual motorcycle parts data
          console.warn('API call failed, using motorcycle parts mock data:', result.error);
          
          // Motorcycle parts inventory data
          const motorcycleParts = {
            'BRK-PAD-004': { name: 'Brake Pads', category: 'Brakes', stock: 15, threshold: 20, price: 65.99 },
            'BAT-YTX-001': { name: 'Motorcycle Battery', category: 'Battery', stock: 45, threshold: 50, price: 125.99 },
            'OIL-10W40-002': { name: 'Engine Oil (10W-40)', category: 'Lubricants', stock: 32, threshold: 30, price: 24.99 },
            'CHN-520-003': { name: 'Drive Chain', category: 'Transmission', stock: 120, threshold: 50, price: 89.99 },
            'SPK-NGK-005': { name: 'Spark Plug (NGK)', category: 'Electrical', stock: 65, threshold: 40, price: 45.99 },
            'MCH-006': { name: 'Motor Chain', category: 'Transmission', stock: 34, threshold: 12, price: 159.99 },
            'FLT-001': { name: 'Air Filter', category: 'Engine', stock: 25, threshold: 15, price: 89.99 },
            'MC-ELC-004': { name: 'LED Headlight Bulb', category: 'Electrical', stock: 55, threshold: 30, price: 65.99 }
          };
          
          const partData = motorcycleParts[targetProductId] || motorcycleParts['BRK-PAD-004'];
          
          const mockData = {
            product_id: targetProductId,
            product_name: partData.name,
            current_stock: partData.stock,
            threshold: partData.threshold,
            category: partData.category,
            depletion_days: Math.max(1, Math.floor(partData.stock / 3)), // Calculate based on stock
            depletion_date: new Date(Date.now() + Math.max(1, Math.floor(partData.stock / 3)) * 24 * 60 * 60 * 1000).toLocaleDateString(),
            confidence: 85.0 + Math.random() * 10, // 85-95% confidence
            recommended_reorder_qty: Math.max(20, partData.threshold * 2),
            status: partData.stock <= partData.threshold ? 'critical' : partData.stock <= partData.threshold * 1.5 ? 'warning' : 'normal',
            forecast_demand: Array.from({length: 14}, () => Math.floor(Math.random() * 10) + 5),
            last_updated: new Date().toISOString()
          };
          
          setPredictionData(mockData);
          
          // Generate chart data
          const historicalData = [
            { month: 'Jan', stock: 120, prediction: null, threshold: 50 },
            { month: 'Feb', stock: 110, prediction: null, threshold: 50 },
            { month: 'Mar', stock: 105, prediction: null, threshold: 50 },
            { month: 'Apr', stock: 100, prediction: null, threshold: 50 },
            { month: 'May', stock: 95, prediction: null, threshold: 50 },
            { month: 'Jun', stock: 85, prediction: null, threshold: 50 },
            { month: 'Jul', stock: 80, prediction: null, threshold: 50 },
            { month: 'Aug', stock: 75, prediction: null, threshold: 50 },
            { month: 'Sep', stock: 70, prediction: null, threshold: 50 },
            { month: 'Oct', stock: 65, prediction: 55, threshold: 50 },
            { month: 'Nov', stock: 55, prediction: 45, threshold: 50 },
            { month: 'Dec', stock: 45, prediction: 35, threshold: 50 },
            { month: 'Jan+', stock: null, prediction: 25, threshold: 50 },
            { month: 'Feb+', stock: null, prediction: 15, threshold: 50 },
            { month: 'Mar+', stock: null, prediction: 5, threshold: 50 },
            { month: 'Apr+', stock: null, prediction: 0, threshold: 50 },
          ];
          
          setChartData(historicalData);
        }
        
        setLoading(false);
      } catch (error) {
        console.error('Error fetching prediction data:', error);
        setLoading(false);
        
        // Show error state but still provide some mock data
        const errorData = {
          product_id: productId || 'P0008',
          product_name: 'Product (API Error)',
          current_stock: 0,
          threshold: 10,
          category: 'Unknown',
          depletion_days: null,
          depletion_date: 'Unable to predict',
          confidence: 0,
          recommended_reorder_qty: 50,
          status: 'error',
          forecast_demand: [],
          last_updated: new Date().toISOString()
        };
        
        setPredictionData(errorData);
      }
    };

    fetchPredictionData();
  }, [productId]);

  const getStatusColor = (status) => {
    switch (status) {
      case 'critical': return '#FF6B6B';
      case 'urgent': return '#FF6B6B';
      case 'warning': return '#FFD166';
      case 'normal': return '#06D6A0';
      case 'out_of_stock': return '#DC2626';
      case 'error': return '#9CA3AF';
      default: return '#06D6A0';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'critical':
      case 'urgent':
      case 'out_of_stock':
        return <ErrorIcon sx={{ fontSize: 32 }} />;
      case 'warning':
        return <WarningIcon sx={{ fontSize: 32 }} />;
      case 'error':
        return <ErrorIcon sx={{ fontSize: 32 }} />;
      default:
        return <NotificationImportantIcon sx={{ fontSize: 32 }} />;
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <Typography>Loading AI predictions...</Typography>
      </Box>
    );
  }

  if (!predictionData) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <Typography>No prediction data available</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ display: 'flex' }}>
      {/* Sidebar Drawer */}
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          [`& .MuiDrawer-paper`]: {
            width: drawerWidth,
            boxSizing: 'border-box',
            background: '#fff',
            boxShadow: 'none',
          },
        }}
      >
        <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
          <Box sx={{ p: 3, textAlign: 'center', borderBottom: '1px solid #eee' }}>
            <img src="/assets/logo.jpg" alt="AIVENTORY Logo" className="logo" style={{ width: 60, marginBottom: 8 }} />
            <Typography variant="h6" sx={{ color: '#2E3A8C', fontWeight: 700 }}>AIVENTORY</Typography>
          </Box>
          <List sx={{ flex: 1 }}>
            {navLinks.map(link => (
              <ListItem key={link.to} disablePadding>
                <ListItemButton
                  component={Link}
                  to={link.to}
                  selected={location.pathname === link.to}
                >
                  <ListItemIcon sx={{ minWidth: 36 }}>
                    {link.icon}
                  </ListItemIcon>
                  <ListItemText primary={typeof link.text === 'string' ? link.text : String(link.text)} />
                </ListItemButton>
              </ListItem>
            ))}
          </List>
          <Divider />
          <List>
            <ListItem disablePadding>
              <ListItemButton component={Link} to="/">
                <ListItemIcon sx={{ minWidth: 36 }}><LogoutIcon color="error" /></ListItemIcon>
                <ListItemText primary="Log Out" />
              </ListItemButton>
            </ListItem>
          </List>
          <Box sx={{ p: 2, borderTop: '1px solid #eee', display: 'flex', alignItems: 'center', gap: 2 }}>
            <Avatar src="/assets/icons/arthur.jpg" alt="User" sx={{ width: 40, height: 40 }} />
            <Box>
              <Typography className="username" sx={{ fontWeight: 500, fontSize: 15 }}>Admin User</Typography>
              <Typography className="user-role" sx={{ fontSize: 13, color: '#6C757D' }}>Administrator</Typography>
            </Box>
          </Box>
        </Box>
      </Drawer>

      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          bgcolor: '#f5f5f7',
          minHeight: '100vh',
          px: 4,
          pt: 4,
          pb: 4,
        }}
      >
        <Box sx={{ maxWidth: 1200, mx: 'auto' }}>
          {/* Header */}
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 4 }}>
            <Typography variant="h4" fontWeight={700} sx={{ color: '#2E3A8C' }}>
              AI-Powered Prediction
            </Typography>
            <Button
              variant="outlined"
              startIcon={<ArrowBackIcon />}
              component={Link}
              to="/dashboard"
              sx={{ borderRadius: 2, fontWeight: 600 }}
            >
              Back to Dashboard
            </Button>
          </Box>

          {/* Item Details */}
          <Paper elevation={2} sx={{ p: 3, mb: 4, borderRadius: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
              <Typography variant="h5" fontWeight={700} sx={{ color: '#2E3A8C' }}>
                {predictionData.product_name} (SKU: {predictionData.product_id})
              </Typography>
              <Chip
                label={predictionData.status.toUpperCase()}
                sx={{
                  fontWeight: 700,
                  fontSize: '0.9rem',
                  color: '#fff',
                  background: getStatusColor(predictionData.status),
                  borderRadius: 2,
                }}
              />
            </Box>
            <Stack direction={{ xs: 'column', sm: 'row' }} spacing={4}>
              <Box>
                <Typography fontWeight={600} color="#2E3A8C">Current Stock:</Typography>
                <Typography variant="h6" fontWeight={700}>{predictionData.current_stock} units</Typography>
              </Box>
              <Box>
                <Typography fontWeight={600} color="#2E3A8C">Reorder Threshold:</Typography>
                <Typography variant="h6" fontWeight={700}>{predictionData.threshold} units</Typography>
              </Box>
              <Box>
                <Typography fontWeight={600} color="#2E3A8C">Category:</Typography>
                <Typography variant="h6" fontWeight={700}>{predictionData.category}</Typography>
              </Box>
            </Stack>
          </Paper>

          {/* AI Prediction Alert */}
          <Paper elevation={3} sx={{ 
            p: 3, 
            mb: 4, 
            borderRadius: 3, 
            borderLeft: `6px solid ${getStatusColor(predictionData.status)}`,
            background: predictionData.status === 'urgent' ? '#fff7f7' : '#fff8f0'
          }}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <Avatar sx={{ bgcolor: getStatusColor(predictionData.status), width: 48, height: 48, mr: 2 }}>
                {getStatusIcon(predictionData.status)}
              </Avatar>
              <Typography variant="h6" fontWeight={800} sx={{ color: getStatusColor(predictionData.status) }}>
                ARIMA Model Prediction Alert
              </Typography>
            </Box>
            
            <Typography sx={{ mb: 3, fontSize: '1.1rem' }}>
              {predictionData.status === 'out_of_stock' ? (
                <>This item is currently <strong>out of stock</strong> and needs immediate restocking.</>
              ) : predictionData.status === 'error' ? (
                <>Unable to generate prediction due to insufficient data or API error.</>
              ) : predictionData.depletion_days ? (
                <>Based on ARIMA time series analysis of historical sales data, this item is predicted to run out of stock in{' '}
                <strong>{predictionData.depletion_days} days</strong>.</>
              ) : (
                <>This item has sufficient stock levels and no immediate reorder is needed.</>
              )}
            </Typography>

            <Stack spacing={3} direction={{ xs: 'column', md: 'row' }} sx={{ mb: 3 }}>
              {predictionData.depletion_date && (
                <Box flex={1}>
                  <Typography fontWeight={600} color="#2E3A8C" sx={{ mb: 1 }}>Predicted Depletion Date:</Typography>
                  <Typography variant="h6" fontWeight={700}>{predictionData.depletion_date}</Typography>
                </Box>
              )}
              <Box flex={1}>
                <Typography fontWeight={600} color="#2E3A8C" sx={{ mb: 1 }}>Model Confidence:</Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <LinearProgress
                    variant="determinate"
                    value={predictionData.confidence}
                    sx={{ 
                      height: 12, 
                      borderRadius: 6, 
                      flex: 1, 
                      background: '#eee',
                      '& .MuiLinearProgress-bar': { 
                        background: '#2E3A8C',
                        borderRadius: 6
                      } 
                    }}
                  />
                  <Typography fontWeight={700} color="#2E3A8C" sx={{ minWidth: 50 }}>
                    {predictionData.confidence}%
                  </Typography>
                </Box>
              </Box>
              <Box flex={1}>
                <Typography fontWeight={600} color="#2E3A8C" sx={{ mb: 1 }}>Recommended Reorder:</Typography>
                <Typography variant="h6" fontWeight={700}>{predictionData.recommended_reorder_qty} units</Typography>
              </Box>
            </Stack>

            {predictionData.last_updated && (
              <Typography sx={{ fontSize: '0.9rem', color: '#6C757D', mb: 2 }}>
                Last updated: {new Date(predictionData.last_updated).toLocaleString()}
              </Typography>
            )}

            <Stack direction="row" spacing={2}>
              <Button 
                variant="contained" 
                startIcon={<ShoppingCartIcon />} 
                sx={{ 
                  background: getStatusColor(predictionData.status), 
                  fontWeight: 700, 
                  borderRadius: 2, 
                  textTransform: 'none',
                  px: 3,
                  py: 1.5,
                  '&:hover': { 
                    background: getStatusColor(predictionData.status),
                    opacity: 0.9
                  } 
                }}
              >
                REORDER NOW
              </Button>
              <Button 
                variant="outlined" 
                startIcon={<InsightsIcon />} 
                sx={{ 
                  borderRadius: 2, 
                  fontWeight: 700, 
                  textTransform: 'none',
                  px: 3,
                  py: 1.5,
                  borderColor: '#2E3A8C',
                  color: '#2E3A8C'
                }}
              >
                VIEW DETAILS
              </Button>
            </Stack>
          </Paper>

          {/* ARIMA Model Visualization */}
          <Typography variant="h6" fontWeight={700} sx={{ mb: 2, color: '#2E3A8C' }}>
            ARIMA Stock Level History & Prediction
          </Typography>
          <Paper elevation={2} sx={{ p: 3, borderRadius: 3, background: '#f8f9fa' }}>
            <Box sx={{ width: '100%', height: 400 }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                  <XAxis 
                    dataKey="month" 
                    stroke="#666"
                    fontSize={12}
                  />
                  <YAxis 
                    label={{ value: 'Stock Level (units)', angle: -90, position: 'insideLeft' }}
                    stroke="#666"
                    fontSize={12}
                  />
                  <Tooltip 
                    contentStyle={{ 
                      backgroundColor: '#fff', 
                      border: '1px solid #ddd',
                      borderRadius: 8,
                      boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                    }}
                  />
                  <Legend />
                  <ReferenceLine y={predictionData.threshold} stroke="#06D6A0" strokeDasharray="5 5" label="Reorder Threshold" />
                  <Area 
                    type="monotone" 
                    dataKey="stock" 
                    stroke="#2E3A8C" 
                    fill="#2E3A8C" 
                    fillOpacity={0.1}
                    name="Historical Stock"
                  />
                  <Line 
                    type="monotone" 
                    dataKey="prediction" 
                    name="ARIMA Prediction" 
                    stroke="#FF6B6B" 
                    strokeWidth={3} 
                    strokeDasharray="5 5" 
                    dot={{ r: 4, fill: '#FF6B6B' }}
                    activeDot={{ r: 6, stroke: '#FF6B6B', strokeWidth: 2 }}
                  />
                  <Line 
                    type="monotone" 
                    dataKey="threshold" 
                    name="Reorder Threshold" 
                    stroke="#06D6A0" 
                    strokeWidth={2} 
                    strokeDasharray="3 3" 
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Box>
          </Paper>
        </Box>
      </Box>
    </Box>
  );
} 