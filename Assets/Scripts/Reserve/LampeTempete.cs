using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class LampeTempete : MonoBehaviour
{
    [SerializeField] private Light point_Light;
    [SerializeField] private GameObject lampe_Flamme;
    [SerializeField] private bool allumee = false;
    [SerializeField] private Renderer Verre;
    [ColorUsage(true, true)]
    [SerializeField] private Color Couleur =new Color(0.945f, 0.8f, 0.6f, 1f); // #F1CC99
    private Material matVerre;
    [SerializeField] private float amplitude =0.15f;
    [SerializeField] private float vitesse = 3.0f;
    private float bruit =0.0f;
    private float bruitCentre =0.0f;
    private float intensityLight =0.0f;

    public void Allumer(bool on)
    {
        point_Light.enabled = on;
        lampe_Flamme.SetActive(on);
        if (on)
        {
            matVerre.SetColor("_EmissionColor", Couleur);
        }
        else
        {
            matVerre.SetColor("_EmissionColor", Color.black);
        }
        
    }
    public void Basculer()
    {
        allumee=!allumee;
        Allumer(allumee);
    }

    // Start is called before the first frame update
    void Start()
    {
        matVerre = Verre.material;
        Allumer(false);
        matVerre.EnableKeyword("_EMISSION");
        intensityLight=point_Light.intensity;

    }

    // Update is called once per frame
    void Update()
    {
        if (allumee)
        {
            bruit=Mathf.PerlinNoise(Time.time*vitesse,0); //centré entre -1 et 1
            bruitCentre=(bruit-0.5f)*2;
            point_Light.intensity=intensityLight*(1+amplitude*bruitCentre);
        }
    }
}
